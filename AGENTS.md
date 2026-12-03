# LearnHub development guide

- Keep application source in `services/`. Build each image independently from the repository root. Shared Python code covers database plumbing, auth, migrations, logging, and health checks.
- Keep one database and restricted credential per owning service. Exchange data through HTTP or RabbitMQ. Cross-service identifiers have no database foreign keys.
- Use versioned Alembic migrations for changes to PostgreSQL. Publish an enrollment event in the same transaction as the state change. Keep consumers idempotent by event ID.
- Keep cancellation, authentication errors, missing records, and dependency failures distinct. Apply deadlines to dependency calls. Keep liveness independent of downstream services.
- Use Node lockfiles and pinned Python requirements. Keep image build and runtime stages separate. Never add secrets or runtime artifacts to build contexts or commits.
- Keep `main` releasable and name topic branches for their Redmine work. Reference the actual Redmine issue in commit messages. Record architecture changes and attach real evidence to finished tickets.
- Keep Week 1 runtime work local in Compose. Update the checkpoint plan and verification record as the engagement moves forward.
