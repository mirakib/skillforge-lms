# LearnHub Technical Specification Document

**Draft 0.1 · 7 December 2026 · Technical Specification v1 for Checkpoint 1**

| Document control | Details |
| --- | --- |
| Document ID and classification | `LH-TSD-01` · Internal to the private project |
| Prepared by and owner | Moshrekul Islam · trainee 30255 |
| Prepared for | BJIT Academy · DevOps & Cloud Engineering · YSD Batch 6 |
| Review and approval register | Engineering lead · reviewer name, decision and date pending |
| Revision history | 0.1 · Checkpoint 1 review draft aligned with the project prompt and local implementation |
| Submission | [Technical Specification task #659893](https://redmine.bjitgroup.com/issues/659893) · [Checkpoint 1 evidence #659900](https://redmine.bjitgroup.com/issues/659900) |

Keep project evidence within the private repository and Redmine project.

**Contents.** [Scope](#3-technical-scope) · [Requirements](#4-technical-requirements-and-constraints) · [Architecture](#5-solution-architecture) · [Application](#7-detailed-application-design) · [Security](#10-security-architecture) · [Deployment](#11-infrastructure-and-deployment-architecture) · [Operations](#16-operations-and-maintenance) · [Acceptance](#18-technical-verification-and-acceptance) · [Appendices](#appendices)

**Figures.** FIG-01 Multiservice architecture (§5) · FIG-02 Enrollment and notification sequence (§7) · FIG-03 Reporting data flow (§8).

**Tables.** TBL-01 Technology versions (§6) · TBL-02 Service specifications (§7) · TBL-03 Health checks (§15). The traceability matrix and gap register are companion documents.

## 1. Executive Summary

LearnHub runs a React web application and four independently built business services. Three Python APIs own separate PostgreSQL databases on one server, while the JavaScript Notifications service owns a MongoDB database. Direct HTTP serves requests that need an immediate answer. A transactional outbox and RabbitMQ deliver notifications in the background. The local Docker Compose baseline supports review of the learning journey. The delivery plan adds reproducible Kubernetes environments, controlled releases, recovery, monitoring and reporting.

## 2. Introduction

This specification describes the engineering baseline for the reviewer and the engineer who will build and operate LearnHub. The Academy handbook and its documentation, AWS and data engineering guidelines in `Context/` govern delivery. The BRD defines requirements and acceptance, while the source files linked here establish implementation. A separate Software Requirements Specification (SRS) was unavailable in the workspace, so functional behavior is traced to the BRD. [BRD](01-brd.md) · [WBS](02-wbs.md)

## 3. Technical Scope

The solution covers registration and sign-in, instructor course publishing, learner enrollment and progress, rosters, in-app notifications and aggregate learning reports. Scope exclusions and audience are defined in BRD §3. The frontend is the browser entry point. External dependencies include the assigned AWS account, image registries and the private Databricks workspace. The engineer owns implementation and evidence, the engineering lead reviews acceptance, and the handover operator uses the approved runbook. [BRD scope](01-brd.md#3-project-scope--boundaries)

## 4. Technical Requirements and Constraints

Handbook §3.1 requires at least four distinct business services plus a customer-facing application, service-owned data in at least two storage technologies, direct communication, background work and more than one implementation language. Section 5 and TBL-02 identify how LearnHub meets each element. Handbook §4 defines ten must-haves across Checkpoints 2–4. The traceability matrix allocates them and `BR-01`–`BR-15` to components and tests. Availability, performance and recovery values from the BRD remain proposed until reviewed. [Requirements Traceability Matrix](technical-specification/requirements-traceability-matrix.md)

## 5. Solution Architecture

**FIG-01 · LearnHub multiservice architecture (implemented local baseline)**

![Student and instructor browser, Nginx, four APIs, service-owned databases, and RabbitMQ](diagrams/multi-service-architecture.svg)

[Mermaid source for FIG-01](diagrams/multi-service-architecture.mmd)

Nginx serves the React single-page app and proxies same-origin `/api/*` requests to the APIs. It blocks `/internal/*` from browsers. Enrollments calls Courses for published content and course ownership and Users for a learner profile. RabbitMQ carries notification events. No service reads a database owned by another service, and cross-service IDs have no database foreign keys. Independent builds and ownership isolate changes, while the shared PostgreSQL instance and single-node deployment plan limit infrastructure overhead and share a failure domain. [Nginx routing](../services/frontend/nginx.conf) · [Architecture decisions](#appendices)

## 6. Technology Stack

**TBL-01 · Declared baseline versions from manifests and image tags**

| Layer | Declared versions | Rationale and evidence |
| --- | --- | --- |
| Web | React 19.2.4, Vite 7.3.8, Nginx 1.30 default image | React handles the interface and Nginx serves it and routes APIs through one browser origin. [Frontend manifest](../services/frontend/package.json) |
| Python APIs | Python 3.13 image series, FastAPI 0.138.0, SQLAlchemy 2.0.45, Alembic 1.17.2 | Typed HTTP inputs, transactional writes and versioned schema evolution. [Pinned dependencies](../services/common/requirements.txt) |
| Notifications | Node.js 24 image series, Express 5.1.0, amqplib 0.10.9 | Runs the HTTP inbox and a long-lived RabbitMQ consumer. [Notifications manifest](../services/notifications/package.json) |
| Stores and broker | PostgreSQL 17, MongoDB 8.0, RabbitMQ 4.2 | Relational integrity, notification documents and asynchronous delivery. Versions are declared by the local Compose image tags. |
| Platform and analytics | Compose baseline; K3s, Terraform, Elastic Container Registry (ECR), CloudWatch, Simple Notification Service (SNS), S3 and Databricks Free Edition planned | Fit the approved single-node footprint, code-based provisioning and mandated reporting path. Pin proposed deployment tool versions when the build definitions are added. |

The default and official fallback images use different tags. Exact runtime image digests belong in environment verification and release records.

## 7. Detailed Application Design

**TBL-02 · Service specifications**

| ID and service | Responsibility and contract | State, dependencies and runtime |
| --- | --- | --- |
| SVC-01 Frontend | React learning and instructor screens; Nginx serves static assets and routes `/api/*`. | Stateless, browser session state in `sessionStorage`. Only Compose host entry point, at `127.0.0.1:8080` by default. [Frontend](../services/frontend/src/main.jsx) · [Nginx](../services/frontend/nginx.conf) |
| SVC-02 Users | FastAPI registration, sign-in and profile. Issues signed JSON Web Tokens (JWTs). | Owns `users_db`; unique email, salted scrypt password hashing. Profile is consumed by Enrollments. [Users](../services/users/main.py) |
| SVC-03 Courses | FastAPI catalog, course and lesson edits, publishing and owner checks. | Owns `courses_db`; lessons reference their course within that database. Internal published-course endpoint serves Enrollments. [Courses](../services/courses/main.py) |
| SVC-04 Enrollments | FastAPI enrollment, progress and instructor rosters. | Owns `enrollment_db`, including the outbox worker's data. Calls Users and Courses over HTTP and publishes to RabbitMQ. [Enrollments](../services/enrollments/main.py) · [Outbox](../services/enrollments/outbox.py) |
| SVC-05 Notifications | Express inbox and read-state API. The background consumer validates and stores messages. | Owns `notifications_db` in MongoDB; consumes `learnhub.notifications.v1`. Stores by event UUID and retries after connection loss. [Notifications](../services/notifications/server.js) |

**FIG-02 · Enrollment request and asynchronous notification delivery**

![Sequence from the React and Nginx entry point through course and profile lookup, transactional enrollment and outbox commit, RabbitMQ, and the notification inbox](diagrams/sequence%20diagram.svg)

[Mermaid source for FIG-02](diagrams/sequence-diagram.mmd)

Repeat enrollment returns the existing row. A unique student/course key also handles concurrent creates. Progress uses the enrolled lesson snapshot, locks the row during updates, and leaves an already-completed lesson unchanged. Final completion writes a `completed` event in the same transaction as progress. The worker uses publisher confirmations before clearing the outbox row. Notifications upserts by event ID and acknowledges after persistence, so retrying a valid delivery does not create another inbox item.

## 8. Data Architecture

The PostgreSQL services each use a dedicated credential and versioned Alembic migrations. Named local volumes persist PostgreSQL, MongoDB and RabbitMQ. Accounts, profiles, rosters, notifications and raw extracts are private. Reporting aggregates counts and excludes direct learner identifiers.

**FIG-03 · Daily reporting flow (planned)**

![Incremental enrollment export to private S3 and Unity Catalog, then Databricks validation, reporting and failure notification](diagrams/learnhub-reporting-data-flow.png)

[Mermaid source](diagrams/learnhub-reporting-data-flow.mmd) · [Editable SVG](diagrams/learnhub-reporting-data-flow.svg)

Before PROD shutdown, a scoped job exports changed enrollment rows using `updated_at`. It retains an immutable, date-partitioned batch in private S3, pushes the same file to Unity Catalog, and advances its checkpoint after both deliveries. Databricks uses bronze, silver and gold layers for raw ingestion, typed deduplication and daily counts. Validate keys, timestamps, completeness and source totals before publishing. Email the failed date, step and reason while retaining the last validated report. Replay or backfill by date and stable enrollment key. [One-time data path evidence #659898](https://redmine.bjitgroup.com/issues/659898)

## 9. API and Integration Specification

The same-origin API uses HTTP/JSON, bearer authentication on protected routes and role or ownership checks in the APIs. Route families are `/api/users`, `/api/courses`, `/api/enrollments` and `/api/notifications`; current paths have no explicit API version. Representative contracts include `POST /api/enrollments` with `course_id`, `PUT /api/enrollments/{id}/lessons/{lesson_id}` and `GET /api/notifications`. FastAPI validates typed input and disables public OpenAPI endpoints. Standard outcomes include `401` for missing or invalid credentials, `403` for role denial, `404` for unavailable records and `503` for dependency failure. Enrollments limits downstream HTTP calls to two seconds each. Its current lookup converts upstream HTTP errors other than `404` to `503`; see GAP-02. [Enrollment route definitions](../services/enrollments/main.py) · [Shared API configuration](../services/common/platform.py)

## 10. Security Architecture

**Implemented.** Signed, expiring JWTs; API-level role and ownership checks; salted password hashes; Nginx rate limiting on registration and login; and isolated datastore credentials and networks. The local broker uses a shared credential. Application images run as a non-root user in the local definitions.

**Planned.** Expose only approved HTTPS frontend access and manage hosts through AWS Systems Manager. Use Parameter Store, scoped workload permissions, separate publisher/consumer rights and private encrypted backups and extracts. Verify network exposure, TLS, least privilege, secret exclusion and report privacy. [Environment variable names](../.env.example) · [Database bootstrap](../infra/postgres/bootstrap.sql)

## 11. Infrastructure and Deployment Architecture

**Implemented local baseline.** Docker Compose runs the frontend, four APIs and three backing systems with only the frontend host port published. The Week 1 Compose and Dockerfile files are local under the repository ignore rules. Use the README, `.env.example`, local container definitions and optional official-image override to reproduce the demo. A clean private checkout depends on provisioned container files. [Local startup](../README.md)

**Planned DEV and PROD.** Build DEV as a local virtual machine with K3s and PROD as one AWS K3s node in Singapore (`ap-southeast-1`) using Terraform and versioned bootstrap. Use one `t3a.medium` with up to 30 GB of `gp3`, approved network ranges and ownership tags. Prefix resources with `trainee-30255-`. Limit external ingress to the frontend, keep APIs and data ports internal, and use persistent volume claims. Verify restart persistence, clean rebuild and measured headroom before fixing workload requests, limits and rollout replica counts. [Terraform provisioning guide](../infra/terraform/run-instruction.md) · [Checkpoint 2 build and evidence plan](02-wbs.md#week-2--build-reproducible-k3s-environments-for-local-dev-and-aws-prod)

The AWS Guideline requires `Name`, `Owner=trainee-30255`, `Project=learnhub`, `Environment=prod` and `CostCenter=bjit-academy-ysd6-devops-cloud-final-project`, plus the Academy permissions boundary on project-created IAM roles. The allocation excludes a NAT gateway, Elastic IP and load balancer. Confirm the approved frontend access route after a scheduled restart.

## 12. Software Engineering Standards

Keep application source in `services/`, build each image from the repository root with separate build and runtime stages, and reuse pinned Python requirements and Node lockfiles. Keep scope and changes traceable to Redmine through reviewed topic-branch pull requests and commit references. Record architecture decisions and exclude secrets and runtime artifacts from the repository. [Development guide](../AGENTS.md) · [Git workflow](git-workflow-guideline.md)

## 13. CI/CD and Release Management

**Planned.** Select affected services, run tests, build and scan each image, publish the approved digest to private ECR, then deploy to DEV and run smoke checks. After recorded client approval, automatically promote the same digest to PROD. For a stateless rollback drill, retain a ready revision, restore the previous digest, and record zero failed user-facing requests during the agreed probe window. Review schema compatibility before promoting database changes.

## 14. Testing and Quality Assurance

The notification unit test checks event mapping and invalid input. The Compose smoke test covers the instructor-to-student journey, access boundaries and delayed notifications, with an optional local dependency recreation drill. The BRD records a prior local demo and sampled data path. These are checkpoint records; current runtime, performance and restore results require their own evidence. [Notification tests](../services/notifications/events.test.js) · [Smoke test](../tests/smoke.py) · [Local demo #659887](https://redmine.bjitgroup.com/issues/659887)

## 15. Observability and Reliability

**TBL-03 · Current health checks**

| Workload | Liveness and readiness behavior |
| --- | --- |
| Frontend | `/health/live` returns process health; Compose probes it. Use an external catalog probe for end-to-end availability. |
| Users and Courses | `/health/live` is independent of downstreams; `/health/ready` queries their own database. |
| Enrollments | Liveness follows the shared Python check; readiness queries the database and Users and Courses readiness with deadlines. Broker health is separate from the enrollment request path. |
| Notifications | Liveness checks the HTTP process; readiness requires active consumption and a MongoDB ping. When consumption is reconnecting, it returns `503`. |
| Dependencies | Compose checks PostgreSQL connectivity, authenticated MongoDB ping and RabbitMQ port connectivity. |

Plan Kubernetes startup and readiness probes, structured log collection with seven-day PROD retention, a CloudWatch dashboard and SNS alerts. Measure successful learner probes divided by all eligible probes during the agreed operating window. The BRD proposes 99.0% availability and p95 ≤2 seconds for catalog and progress requests at ten concurrent users. Record actual probe results, response time and failure and recovery timestamps. [BRD targets](01-brd.md#7-non-functional--enterprise-compliance-requirements)

## 16. Operations and Maintenance

Plan daily operating-day PostgreSQL and MongoDB backups to private S3 before shutdown. Retain versioned cluster and broker recovery inputs and record limits for already-published messages lost with a broker volume. Restore both stores in isolation, verify representative records and measure recovery time and the last recoverable data point. BRD `NFR-04` proposes recovery time ≤60 minutes and recovery point ≤24 hours; retention and holiday coverage await agreement. Automate AWS workday stop/start, verify healthy restart, and review spend twice a week. The runbook, recovery report and cost report carry operator procedures and results.

## 17. Assumptions, Constraints, Dependencies, and Risks

The single-node allocation constrains availability and headroom. PROD ingress and deployment identity, backup retention, the reporting day boundary and the measurement window remain review items. The gap register gives the impact, evidence, responsible role and planned action for each item. [Technical Gap Analysis](technical-specification/technical-gap-analysis.md)

## 18. Technical Verification and Acceptance

At Checkpoint 2, demonstrate clean DEV and PROD rebuilds and a passing learner workflow. At Checkpoint 3, show matching image digests, approval, rollback probe results and a delivered operational alert. At Checkpoint 4, show restored records with measured recovery, denied access checks, report validation and replay, attributable costs and operator handover evidence. Acceptance is recorded by the engineering lead. The RTM links each check to its source requirement and shows where evidence exists. [Requirements Traceability Matrix](technical-specification/requirements-traceability-matrix.md)

## 19. Technical Deliverables and Handover

Submit this Markdown specification and diagram sources with the Checkpoint 1 evidence. At Checkpoint 4, provide the final Technical Specification, decision records, Operations Runbook, Recovery Plan and Test Report, and Cost Report. The release declaration and cleanup proof follow the handbook's handover process. The receiving engineer should be able to rebuild the platform and follow the tested procedures. [Technical specification review #659893](https://redmine.bjitgroup.com/issues/659893) · [Final specification task #660845](https://redmine.bjitgroup.com/issues/660845)

## 20. Document and Change Governance

Version and date the specification in Git. Link decision records and update affected diagrams, requirements and verification evidence as designs change. The engineer submits material changes through the Redmine task and a reviewed pull request. The engineering lead records scope and acceptance decisions. Update the final specification to match the deployed platform and actual verification results.

## Appendices

| Reference | Location |
| --- | --- |
| A · Architecture and workflow | FIG-01–FIG-03 above link to editable Mermaid sources and rendered images. |
| B–E · Services, API, configuration and versions | §§6–11 link to service source and manifests, API contracts, and [environment names](../.env.example). |
| F · Architecture decision records | [ADR-0001 Service-owned stores](adr/0001-service-owned-stores.md) · [ADR-0002 Transactional notification outbox](adr/0002-transactional-notification-outbox.md) · [ADR-0003 Single-node K3s deployment](adr/0003-single-node-k3s-deployment.md) |
| G · Repository layout | Application in `services/`, database bootstrap in `infra/`, verification in `tests/`, and project documents in `docs/`. |
| H–I · Traceability and gaps | [Requirements Traceability Matrix](technical-specification/requirements-traceability-matrix.md) · [Technical Gap Analysis](technical-specification/technical-gap-analysis.md) |
| J · Glossary and references | [BRD glossary](01-brd.md#10-glossary-of-terms) · [WBS](02-wbs.md) · Academy guidelines listed in §2. |
