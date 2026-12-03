db.getSiblingDB('notifications_db').createUser({
  user: 'learnhub_notifications',
  pwd: process.env.NOTIFICATIONS_DB_PASSWORD,
  roles: [{ role: 'readWrite', db: 'notifications_db' }],
});
