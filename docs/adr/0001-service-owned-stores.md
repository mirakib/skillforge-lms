# ADR-0001 · Service-owned stores on shared local infrastructure

**7 December 2026 · Implemented baseline · Rationale inferred from the repository**

- **Context and problem.** Handbook §3.1 requires independent business services and two storage technologies within the project's limited infrastructure footprint.
- **Options.** A shared schema would simplify queries but couple services. Separate physical database servers would increase isolation and resource use. Separate owned databases on one PostgreSQL instance plus MongoDB preserves logical ownership within the current footprint.
- **Decision.** Users, Courses and Enrollments each own a PostgreSQL database and credential. Notifications owns its MongoDB database. Services exchange information through HTTP or RabbitMQ.
- **Consequences.** Service-level migrations and access controls are independent. Relational services share a server failure domain, and cross-service reads require explicit calls or copied reference data.
- **Traceability.** Handbook §3.1 and §4 item 7 · BR-06 and BR-10. [Database bootstrap](../../infra/postgres/bootstrap.sql) · [MongoDB initialization](../../infra/mongo/init.js)
