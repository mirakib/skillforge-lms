# ADR-0001 · Service-owned stores on shared local infrastructure

**7 December 2026 · Implemented baseline · Rationale inferred from the repository**

| Aspect | Summary |
| --- | --- |
| **Decision** | Users, Courses, and Enrollments each own a database and credential on shared PostgreSQL. Notifications owns its MongoDB database. Services exchange data over HTTP or RabbitMQ. |
| **Constraint** | The project requires independent services and two storage technologies within a limited infrastructure footprint. |
| **Alternatives** | A shared schema couples services. Dedicated database servers improve isolation and use more resources. |
| **Trade-offs** | Services control their migrations and access. A PostgreSQL outage affects all three relational services. Cross-service reads use API calls or copied data. |

**Traceability** · Handbook §3.1 and §4 item 7 · BR-06, BR-10 · [PostgreSQL bootstrap](../../infra/postgres/bootstrap.sql) · [MongoDB initialization](../../infra/mongo/init.js)
