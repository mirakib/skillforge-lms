# LearnHub

LearnHub is a self-paced learning management system. Instructors publish courses with written lessons and video links, then use course rosters to follow their students' progress. Students browse the public catalog, enroll, and mark lessons complete. Their inbox records enrollment and course completion.

## Application and services

LearnHub has one web frontend and four backend services. The browser uses a single origin. NGINX serves the React app and routes requests under `/api/` to the appropriate backend.

![LearnHub application diagram showing the frontend, backend services, and their data dependencies](docs/diagrams/LearnHub-Application-Diagram.png)

| Service | Technology and data | Responsibility |
| --- | --- | --- |
| [Frontend](services/frontend) | React, Vite, NGINX | Serves the student and instructor screens and proxies browser API requests. |
| [Users](services/users) | Python, FastAPI, PostgreSQL (`users_db`) | Registers students, authenticates accounts, issues JWTs, and provides learner profiles. |
| [Courses](services/courses) | Python, FastAPI, PostgreSQL (`courses_db`) | Lets instructors edit and publish their own courses and lessons. Serves the public catalog and supplies published course details to Enrollments. |
| [Enrollments](services/enrollments) | Python, FastAPI, PostgreSQL (`enrollment_db`) | Records enrollments and lesson completion, calculates progress, and provides rosters to course owners. |
| [Notifications](services/notifications) | Node.js, Express, RabbitMQ, MongoDB (`notifications_db`) | Consumes enrollment and completion events, stores inbox entries, and lets students mark them as read. |

The three Python services share a PostgreSQL server. Each owns its database and manages schema changes with Alembic. Enrollments gets course and profile data from the owning services over HTTP.

When a student enrolls, Enrollments saves the enrollment and a pending notification event in one database transaction. A background worker publishes the event to RabbitMQ. Notifications stores it by event ID, so a delivery retry produces a single inbox entry. Course completion follows the same path. [Enrollment sequence diagram](docs/diagrams/LearnHub-Sequence-Diagram.png)

## Deployment architecture

DEV runs on single-node K3s in Ubuntu on WSL2. PROD runs on single-node K3s on AWS EC2 in Singapore. Traefik routes incoming requests to the frontend. PostgreSQL, MongoDB, and RabbitMQ keep their data on persistent volumes.

![LearnHub deployment architecture across DEV, AWS production, and connected services](docs/diagrams/learnhub-architecture-v1.drawio.png)

| Area | How LearnHub uses it |
| --- | --- |
| Infrastructure | Terraform provisions the AWS network, EC2 node, private ECR repositories, S3 storage, IAM roles, and scheduled instance start and stop. |
| Delivery | GitHub Actions tests and scans changes, publishes images to ECR, and records image digests in Git. Argo CD Core reconciles the Helm chart on each cluster. DEV verification gates promotion to PROD. |
| Monitoring | Grafana Alloy sends metrics to Grafana Cloud Prometheus and application logs to Loki. An internal probe checks the catalog through the frontend. |
| Backup and reporting | One PROD CronJob backs up the three PostgreSQL databases and the MongoDB notification database to S3. A second exports enrollment data to S3 and Databricks, where validated batches feed the private reporting dashboard. |

## Run locally

From the repository root in Bash or WSL, copy `.env.example` to `.env` on first setup. Set each required secret and use at least 32 bytes for `JWT_SECRET`. Set `DEMO_PASSWORD` to seed demo accounts for the end-to-end smoke test. Then start the stack with Docker Compose v2.

```bash
docker login dhi.io
docker compose up --build -d --wait
```

Open `http://localhost:8080` or the port configured in `LEARNHUB_PORT`. With demo accounts enabled, run `python3 tests/smoke.py` to exercise the instructor and student workflows. [Local setup guide](docs/argo-deployment.md#run-locally-with-docker-compose) · [Release workflow](docs/argo-deployment.md#run-the-workflow) · [K3s deployment guide](docs/deployment.md)

## Operational handover

| Document | What it covers |
|---|---|
| [Release Declaration](docs/09-release-declaration.md) | Verified `v1.0.0`, image digests, scan results and known issues |
| [Final Technical Specification](docs/04-technical-specification.md) · [Architecture decisions](docs/adr/README.md) | Deployed application, infrastructure, monitoring and reporting design |
| [Operations Runbook](docs/06-runbook.md) · [Recovery Plan and Test Report](docs/07-recovery.md) | Rebuild, rollout, alert response, backup and measured recovery |
| [AWS Cost Report](docs/08-cost-report.md) | Posted costs and usage estimates |

