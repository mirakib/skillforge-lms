export const queue = 'learnhub.notifications.v1';
const uuid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i;

export function notificationFor(event) {
  if (!event || !uuid.test(event.id) || !uuid.test(event.student_id) ||
      !uuid.test(event.course_id) || typeof event.course_title !== 'string' ||
      !event.course_title || event.course_title.length > 120) {
    throw new Error('Invalid notification event');
  }
  const titles = { enrolled: 'Enrollment confirmed', completed: 'Course completed' };
  if (!Object.hasOwn(titles, event.kind)) throw new Error('Unknown notification event');
  return {
    _id: event.id,
    userId: event.student_id,
    courseId: event.course_id,
    title: titles[event.kind],
    message: event.kind === 'enrolled'
      ? `You’re enrolled in ${event.course_title}.`
      : `You completed ${event.course_title}. Well done!`,
    createdAt: new Date(),
    readAt: null,
  };
}

export function isUuid(value) {
  return typeof value === 'string' && uuid.test(value);
}
