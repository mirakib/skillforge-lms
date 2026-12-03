import assert from 'node:assert/strict';
import test from 'node:test';
import { notificationFor } from './events.js';

const event = {
  id: '5a2632d5-c5ca-4f2f-a633-36af40c709ac',
  kind: 'enrolled',
  student_id: '796f2699-7c29-457b-9ed6-4507a0ae722f',
  course_id: '243a1969-3858-48e5-acf5-af7e69781850',
  course_title: 'Docker Fundamentals',
};

test('maps both event types and preserves the deduplication key', () => {
  const first = notificationFor(event);
  assert.equal(first._id, event.id);
  assert.equal(first.userId, event.student_id);
  assert.equal(first.readAt, null);
  assert.equal(notificationFor(event)._id, first._id);
  assert.equal(notificationFor({ ...event, kind: 'completed' }).title, 'Course completed');
});

test('rejects invalid routing data and unknown event types', () => {
  assert.throws(() => notificationFor({ ...event, student_id: 'unknown' }));
  assert.throws(() => notificationFor({ ...event, kind: 'toString' }));
  assert.throws(() => notificationFor(null));
});
