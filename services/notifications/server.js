import { setTimeout as delay } from 'node:timers/promises';
import amqp from 'amqplib';
import express from 'express';
import jwt from 'jsonwebtoken';
import { MongoClient } from 'mongodb';
import { isUuid, notificationFor, queue } from './events.js';

const { JWT_SECRET, MONGO_USER, MONGO_PASSWORD, AMQP_USER, AMQP_PASSWORD } = process.env;
if (!JWT_SECRET || Buffer.byteLength(JWT_SECRET) < 32) throw new Error('JWT_SECRET is too short');

const mongoHost = process.env.MONGO_HOST || 'mongodb';
const mongo = new MongoClient(
  `mongodb://${encodeURIComponent(MONGO_USER)}:${encodeURIComponent(MONGO_PASSWORD)}@${mongoHost}:27017/notifications_db`,
  { serverSelectionTimeoutMS: 3000, connectTimeoutMS: 2500, timeoutMS: 5000 },
);
const database = mongo.db('notifications_db');
const notifications = database.collection('notifications');
const log = (event, details = {}) => console.log(JSON.stringify({ service: 'notifications', event, ...details }));
const app = express();
app.disable('x-powered-by');

let broker;
let consuming = false;
let stopping = false;

async function handleMessage(channel, message) {
  let record;
  try {
    record = notificationFor(JSON.parse(message.content.toString()));
  } catch {
    log('invalid_event');
    channel.reject(message, false);
    return;
  }
  try {
    await notifications.updateOne({ _id: record._id }, { $setOnInsert: record }, { upsert: true });
    channel.ack(message);
  } catch (error) {
    if (error.code === 11000) {
      channel.ack(message);
      return;
    }
    // Closing the channel returns unacknowledged deliveries to RabbitMQ.
    log('notification_retry', { error: error.name });
    await channel.close().catch(() => {});
  }
}

async function consume() {
  while (!stopping) {
    try {
      await mongo.connect();
      await notifications.createIndex({ userId: 1, createdAt: -1 });
      if (stopping) break;
      broker = await amqp.connect({
        protocol: 'amqp', hostname: process.env.AMQP_HOST || 'rabbitmq',
        username: AMQP_USER, password: AMQP_PASSWORD, heartbeat: 15,
      }, { timeout: 4000 });
      broker.on('error', error => log('broker_error', { error: error.name }));
      const disconnected = new Promise(resolve => broker.once('close', resolve));
      if (stopping) break;
      const channel = await broker.createChannel();
      channel.on('error', error => log('channel_error', { error: error.name }));
      const channelClosed = new Promise(resolve => channel.once('close', resolve));
      await channel.assertQueue(queue, { durable: true });
      await channel.prefetch(1);
      await channel.consume(queue, message => {
        if (message) handleMessage(channel, message).catch(error => log('delivery_closed', { error: error.name }));
        else channel.close().catch(() => {});
      });
      consuming = true;
      log('consumer_connected');
      await Promise.race([channelClosed, disconnected]);
    } catch (error) {
      log('consumer_retry', { error: error.name });
    } finally {
      consuming = false;
      if (broker) await broker.close().catch(() => {});
      broker = undefined;
    }
    if (!stopping) await delay(2000);
  }
}

app.use((request, response, next) => {
  const started = Date.now();
  if (!request.path.startsWith('/health/')) {
    response.once('finish', () => log('request', {
      method: request.method, path: request.path, status: response.statusCode, duration_ms: Date.now() - started,
    }));
  }
  next();
});

app.get('/health/live', (_request, response) => response.json({ status: 'live' }));
app.get('/health/ready', async (_request, response) => {
  if (!consuming) return response.status(503).json({ detail: 'Notification consumer is reconnecting.' });
  await database.command({ ping: 1 });
  response.json({ status: 'ready' });
});

app.use('/api/notifications', (request, response, next) => {
  try {
    const token = /^Bearer (\S+)$/i.exec(request.get('authorization') || '')?.[1];
    const claims = jwt.verify(token, JWT_SECRET, {
      algorithms: ['HS256'], audience: 'learnhub', issuer: 'learnhub-users',
    });
    if (!isUuid(claims.sub) || !Number.isFinite(claims.exp)) throw new Error('Invalid claims');
    request.userId = claims.sub;
    next();
  } catch {
    response.set('WWW-Authenticate', 'Bearer').status(401).json({ detail: 'Sign in to continue.' });
  }
});

app.get('/api/notifications', async (request, response) => {
  const filter = { userId: request.userId };
  const [items, unread] = await Promise.all([
    notifications.find(filter).sort({ createdAt: -1 }).limit(50).toArray(),
    notifications.countDocuments({ ...filter, readAt: null }),
  ]);
  response.json({ items, unread });
});

app.patch('/api/notifications/read-all', async (request, response) => {
  await notifications.updateMany({ userId: request.userId, readAt: null }, { $set: { readAt: new Date() } });
  response.sendStatus(204);
});

app.patch('/api/notifications/:id/read', async (request, response) => {
  const result = await notifications.updateOne(
    { _id: request.params.id, userId: request.userId },
    [{ $set: { readAt: { $ifNull: ['$readAt', '$$NOW'] } } }],
  );
  if (!result.matchedCount) return response.status(404).json({ detail: 'Notification not found.' });
  response.sendStatus(204);
});

app.use((error, _request, response, _next) => {
  log('storage_error', { error: error.name });
  response.status(503).json({ detail: 'Notifications are temporarily unavailable.' });
});

const server = app.listen(8000, '0.0.0.0', () => log('started'));
const consumer = consume();

async function shutdown() {
  if (stopping) return;
  stopping = true;
  server.close();
  if (broker) await broker.close().catch(() => {});
  await consumer;
  await mongo.close();
}

process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);
