const admin = db.getSiblingDB('admin');
const adminUser = 'learnhub_admin';
const adminPassword = process.env.MONGO_ADMIN_PASSWORD;

try {
  admin.auth(adminUser, adminPassword);
} catch (error) {
  if (error.code !== 18) throw error;
  // MongoDB permits creating the first administrator from loopback.
  admin.createUser({ user: adminUser, pwd: adminPassword, roles: ['root'] });
  admin.auth(adminUser, adminPassword);
}

const notifications = db.getSiblingDB('notifications_db');
const notificationsUser = 'learnhub_notifications';
if (!notifications.getUser(notificationsUser)) {
  notifications.createUser({
    user: notificationsUser,
    pwd: process.env.NOTIFICATIONS_DB_PASSWORD,
    roles: [{ role: 'readWrite', db: notifications.getName() }],
  });
}
