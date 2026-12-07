# ADR-0002 · Transactional notification outbox

**7 December 2026 · Implemented baseline · Rationale inferred from the repository**

- **Context and problem.** BR-05 requires enrollment and progress to continue during a notification outage and the notice to appear once after recovery.
- **Options.** A synchronous call would couple the learner request to Notifications. A standalone publish after committing would leave a failure window between the database write and the publish. A transactional outbox stores both the state change and event together.
- **Decision.** Store the event in Enrollments' transaction. Publish with RabbitMQ confirmations and store a notification by event UUID before acknowledging consumption.
- **Consequences.** The learner request can succeed while the broker recovers, and retries deduplicate. Delivery is eventual. Outbox backlog, broker persistence and duplicate delivery still need monitoring and recovery checks.
- **Traceability.** BR-03–BR-05 and BR-09. [Enrollment transaction](../../services/enrollments/main.py) · [Publisher](../../services/enrollments/outbox.py) · [Consumer](../../services/notifications/server.js)
