# ADR-0002 · Transactional notification outbox

**7 December 2026 · Implemented baseline · Rationale inferred from the repository**

| Aspect | Summary |
| --- | --- |
| **Decision** | Commit enrollment changes and outbox events in one transaction. Publish with RabbitMQ confirmations. The consumer deduplicates by event UUID and acknowledges after storing the notification. |
| **Constraint** | Enrollment and progress must continue during notification outages. Each notice should appear once after recovery. |
| **Alternatives** | A synchronous call makes learner requests depend on Notifications. Publishing after commit can lose an event if the process fails before sending it. |
| **Trade-offs** | Delivery is eventual. Monitor the outbox backlog and verify broker persistence and deduplication during recovery. |

**Traceability** · BR-03–BR-05, BR-09 · [Enrollment transaction](../../services/enrollments/main.py) · [Publisher](../../services/enrollments/outbox.py) · [Consumer](../../services/notifications/server.js)
