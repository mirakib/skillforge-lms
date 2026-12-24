# LearnHub

LearnHub is a self-paced learning management system where instructors publish courses and students work through them at their own pace.

## What you can do

- **Students** can browse the course catalog, enroll in published courses, complete lessons, track their progress, and receive in-app notifications when they enroll or finish a course.
- **Instructors** can build courses with written lessons and external video links, publish them to the catalog, and view enrollment rosters and learner progress.

## Architecture

Nginx serves the React application and routes browser requests to four independently built backend services. Each backend owns its data. Users, Courses, and Enrollments each use a separate database on a shared PostgreSQL server. Notifications stores the inbox in MongoDB.

![LearnHub multiservice architecture showing the browser, Nginx, four backend services, PostgreSQL, MongoDB, and RabbitMQ](docs/diagrams/multi-service-architecture.svg)

| Component | Technology | Responsibility |
| --- | --- | --- |
| Frontend | React, Vite, Nginx | Student and instructor interfaces and API routing |
| Users | Python, FastAPI, PostgreSQL | Registration, sign-in, and profiles |
| Courses | Python, FastAPI, PostgreSQL | Course catalog, lesson management, and publishing |
| Enrollments | Python, FastAPI, PostgreSQL | Enrollments, lesson progress, and instructor rosters |
| Notifications | Node.js, Express, MongoDB | In-app inbox and notification read status |

## How enrollment works

When a student enrolls or completes a course, the Enrollments service saves the change and a corresponding event in the same database transaction. A background worker publishes the event to RabbitMQ. The Notifications service stores it by event ID so a retry leaves a single inbox entry. The student’s request can complete while the notification is still being delivered.

![Sequence diagram showing the enrollment request, database transaction, and asynchronous RabbitMQ notification delivery](docs/diagrams/sequence%20diagram.svg)

## How it runs

| Goal | Instructions |
|---|---|
| Run locally with Docker Compose | [Local setup and smoke test](docs/argo-deployment.md#run-locally-with-docker-compose) |
| Publish to ECR or deploy to DEV and PROD | [GitHub Actions and Argo CD runbook](docs/argo-deployment.md#run-the-workflow) |
| Inspect Kubernetes resources or perform manual Helm maintenance | [K3s deployment guide](docs/deployment.md) |

## Operational handover

| Document | What it covers |
|---|---|
| [Release Declaration](docs/09-release-declaration.md) | Verified `v1.0.0`, image digests, scan results and known issues |
| [Final Technical Specification](docs/04-technical-specification.md) · [Architecture decisions](docs/adr/README.md) | Deployed application, infrastructure, monitoring and reporting design |
| [Operations Runbook](docs/06-runbook.md) · [Recovery Plan and Test Report](docs/07-recovery.md) | Rebuild, rollout, alert response, backup and measured recovery |
| [AWS Cost Report](docs/08-cost-report.md) | Posted costs and usage estimates |

