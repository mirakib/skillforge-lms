# LearnHub Technical Specification Document

**Version 0.2 · 14 December 2026 · Checkpoint 2 platform update**

| Document control | Details |
| --- | --- |
| Document ID and classification | `LH-TSD-01` · Internal to the private project |
| Prepared by and owner | Moshrekul Islam · trainee 30255 |
| Prepared for | BJIT Academy · DevOps & Cloud Engineering · YSD Batch 6 |
| Review and approval register | Engineering lead · reviewer name, decision and date pending |
| Revision history | 0.1 (7 December) · Checkpoint 1 local baseline. 0.2 (14 December) · Documented the WSL2 DEV cluster, shared Helm chart, AWS PROD infrastructure and release verification. |
| Submission | [Technical Specification task #659893](https://redmine.bjitgroup.com/issues/659893) · [Checkpoint 2 evidence #660785](https://redmine.bjitgroup.com/issues/660785) |

Keep project evidence within the private repository and Redmine project.

**Contents.** [Scope](#3-technical-scope) · [Requirements](#4-technical-requirements-and-constraints) · [Architecture](#5-solution-architecture) · [Application](#7-detailed-application-design) · [Security](#10-security-architecture) · [Deployment](#11-infrastructure-and-deployment-architecture) · [Operations](#16-operations-and-maintenance) · [Acceptance](#18-technical-verification-and-acceptance) · [Appendices](#appendices)

**Figures.** FIG-01 Application and data flow (§5) · FIG-02 Enrollment and notification sequence (§7) · FIG-03 Reporting data flow (§8).

**Tables.** TBL-01 Technology versions (§6) · TBL-02 Service specifications (§7) · TBL-03 Health checks (§15).

## 1. Executive Summary

LearnHub runs a React web application and four independently built business services. Three Python APIs own separate PostgreSQL databases on one server, while the JavaScript Notifications service owns a MongoDB database. Direct HTTP serves requests that need an immediate answer. A transactional outbox and RabbitMQ deliver notifications in the background. One Helm chart deploys LearnHub to single-node K3s in local Ubuntu WSL2 and to a Terraform-provisioned EC2 instance in Singapore. The December 11 Checkpoint 2 deployment verified the same eight ECR image digests in DEV and PROD. [Checkpoint 2 evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_2_Evidence)

## 2. Introduction

This specification describes the engineering baseline for the reviewer and the engineer who will build and operate LearnHub. The Academy handbook and its documentation, AWS and data engineering guidelines in `Context/` govern delivery. The BRD defines requirements and acceptance, while the source files linked here establish implementation. A separate Software Requirements Specification (SRS) was unavailable in the workspace, so functional behavior is traced to the BRD. [BRD](01-brd.md) · [WBS](02-wbs.md)

## 3. Technical Scope

The solution covers registration and sign-in, instructor course publishing, learner enrollment and progress, rosters, in-app notifications and aggregate learning reports. Scope exclusions and audience are defined in BRD §3. The frontend is the browser entry point. External dependencies include the assigned AWS account, image registries and the private Databricks workspace. The engineer owns implementation and evidence, the engineering lead reviews acceptance, and the handover operator uses the approved runbook. [BRD scope](01-brd.md#3-project-scope--boundaries)

## 4. Technical Requirements and Constraints

Handbook §3.1 requires at least four distinct business services plus a customer-facing application, service-owned data in at least two storage technologies, direct communication, background work and more than one implementation language. Section 5 and TBL-02 identify how LearnHub meets each element. Handbook §4 defines ten must-haves across Checkpoints 2–4. The BRD records `BR-01`–`BR-15` and the WBS links checkpoint work to Redmine tasks. Availability, performance and recovery values from the BRD remain proposed until reviewed. [BRD](01-brd.md) · [WBS](02-wbs.md)

## 5. Solution Architecture

**FIG-01 · LearnHub application and data flow**

![Student and instructor browser, Nginx, four APIs, service-owned databases, and RabbitMQ](diagrams/multi-service-architecture.svg)

[Mermaid source for FIG-01](diagrams/multi-service-architecture.mmd)

Nginx serves the React single-page app and proxies same-origin `/api/*` requests to the APIs. It blocks `/internal/*` from browsers. Enrollments calls Courses for published content and course ownership and Users for a learner profile. RabbitMQ carries notification events. No service reads a database owned by another service, and cross-service IDs have no database foreign keys. Traefik routes browser traffic to the frontend Service when the chart's ingress is enabled. The shared PostgreSQL instance and single K3s node per environment each create a shared failure domain. [Nginx routing](../services/frontend/nginx.conf) · [Helm ingress](../infra/helm/learnhub/templates/ingress.yaml) · [Architecture decisions](#appendices)

## 6. Technology Stack

**TBL-01 · Declared baseline versions from manifests and image tags**

| Layer | Declared versions | Rationale and evidence |
| --- | --- | --- |
| Web | React 19.2.4, Vite 7.3.8, Nginx 1.30 default image | React handles the interface and Nginx serves it and routes APIs through one browser origin. [Frontend manifest](../services/frontend/package.json) |
| Python APIs | Python 3.13 image series, FastAPI 0.138.0, SQLAlchemy 2.0.45, Alembic 1.17.2 | Typed HTTP inputs, transactional writes and versioned schema evolution. [Pinned dependencies](../services/common/requirements.txt) |
| Notifications | Node.js 24 image series, Express 5.1.0, amqplib 0.10.9 | Runs the HTTP inbox and a long-lived RabbitMQ consumer. [Notifications manifest](../services/notifications/package.json) |
| Stores and broker | PostgreSQL 17, MongoDB 8.0, RabbitMQ 4.2 | Relational integrity, notification documents and asynchronous delivery. Versions are declared by the local Compose image tags. |
| Platform | Docker Compose for the local baseline. K3s `v1.37.3+k3s1`, Helm and Traefik for DEV and PROD. Terraform, EC2, private ECR, S3 and Systems Manager for PROD. | The DEV bootstrap and PROD Terraform inputs declare the platform versions. [DEV bootstrap](../infra/dev/bootstrap-k3s.sh) · [PROD inputs](../infra/terraform/environments/prod/prod.tfvars.example) |
| Monitoring and analytics | K3s workload probes and node metrics. CloudWatch dashboards, SNS alerts and scheduled Databricks reporting are planned. | Checkpoint 2 measured PROD headroom and linked the one-time data path test. [PROD metrics](https://redmine.bjitgroup.com/issues/660781) · [Data path test](https://redmine.bjitgroup.com/issues/659898) |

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

The PostgreSQL services each use a dedicated credential and versioned Alembic migrations. In Kubernetes, PostgreSQL, MongoDB and RabbitMQ each use a persistent volume claim backed by local storage on their K3s node. Named volumes serve the Compose baseline. Accounts, profiles, rosters, notifications and raw extracts are private. Reporting aggregates counts and excludes direct learner identifiers. [Shared Helm storage settings](../infra/helm/learnhub/values.yaml)

**FIG-03 · Daily reporting flow (planned)**

![Incremental enrollment export to private S3 and Unity Catalog, then Databricks validation, reporting and failure notification](diagrams/learnhub-reporting-data-flow.png)

[Mermaid source](diagrams/learnhub-reporting-data-flow.mmd) · [Editable SVG](diagrams/learnhub-reporting-data-flow.svg)

Before PROD shutdown, a scoped job exports changed enrollment rows using `updated_at`. It retains an immutable, date-partitioned batch in private S3, pushes the same file to Unity Catalog, and advances its checkpoint after both deliveries. Databricks uses bronze, silver and gold layers for raw ingestion, typed deduplication and daily counts. Validate keys, timestamps, completeness and source totals before publishing. Email the failed date, step and reason while retaining the last validated report. Replay or backfill by date and stable enrollment key. [One-time data path evidence #659898](https://redmine.bjitgroup.com/issues/659898)

## 9. API and Integration Specification

The same-origin API uses HTTP/JSON, bearer authentication on protected routes and role or ownership checks in the APIs. Route families are `/api/users`, `/api/courses`, `/api/enrollments` and `/api/notifications`. Current paths have no explicit API version. Representative contracts include `POST /api/enrollments` with `course_id`, `PUT /api/enrollments/{id}/lessons/{lesson_id}` and `GET /api/notifications`. FastAPI validates typed input and disables public OpenAPI endpoints. Standard outcomes include `401` for missing or invalid credentials, `403` for role denial, `404` for unavailable records and `503` for dependency failure. Enrollments limits downstream HTTP calls to two seconds each. Its current lookup converts upstream HTTP errors other than `404` to `503`. [Enrollment route definitions](../services/enrollments/main.py) · [Shared API configuration](../services/common/platform.py)

## 10. Security Architecture

**Application and cluster.** Signed, expiring JWTs, API role and ownership checks, salted password hashes, and Nginx rate limiting protect access. Application containers run as non-root. The chart uses cluster-internal Services and NetworkPolicies to limit access to the APIs, databases and broker. [NetworkPolicies](../infra/helm/learnhub/templates/network-policies.yaml) · [ADR-0004](adr/0004-docker-hardened-images.md)

**PROD access and secrets.** Administrators connect through AWS Systems Manager Session Manager. The security group can allow frontend TCP 80 and 443 from approved sources. The December 11 reachability check exercised HTTP from an allowlisted workstation. HTTPS requires an approved hostname and TLS Secret. The deployment design reads eight application `SecureString` parameters through the node role and creates Kubernetes Secrets in `learnhub-prod`. [PROD deployment guide](deployment.md#prod-deployment) · [PROD node permissions](../infra/terraform/environments/prod/iam.tf) · [Parameter seeding](../infra/prod/seed-parameters.py)

## 11. Infrastructure and Deployment Architecture

**Local DEV.** The Compose baseline uses the tracked Dockerfiles and local `.env` settings. The Checkpoint 2 DEV environment runs single-node K3s in Ubuntu WSL2 with bundled Traefik and ServiceLB. `infra/dev/bootstrap-k3s.sh` prepares K3s. `infra/dev/deploy.sh` imports local images and installs the chart for a local-build deployment. The GitHub Actions release path deploys ECR digests through the self-hosted WSL2 runner. [Local startup](../README.md) · [DEV deployment guide](deployment.md#5-deploy-and-verify)

**Shared Helm chart.** The chart renders five Deployments for the frontend and four APIs, three StatefulSets for PostgreSQL, MongoDB and RabbitMQ, and a PostgreSQL bootstrap Job for a fresh install. The API and data Services stay inside the cluster. The frontend Ingress, image references, resource settings and storage class are configurable. Each stateful workload uses a persistent volume claim. [Chart](../infra/helm/learnhub/Chart.yaml) · [DEV values](../infra/helm/learnhub/values-dev.yaml) · [PROD values](../infra/helm/learnhub/values-prod.yaml)

**AWS PROD.** The `infra/terraform/bootstrap` stack creates a dedicated private, encrypted S3 state bucket from local state. The `infra/terraform/environments/prod` stack stores state in that bucket with S3 lock-file locking and uses the naming, network and K3s node modules. The stack provisions the VPC and security group, ECR repositories, project buckets, IAM, SSM configuration and EventBridge schedules. The node is one `t3a.medium` in Singapore (`ap-southeast-1`) with Standard CPU credits, IMDSv2 and a 30 GiB encrypted `gp3` root volume in the example configuration. Cloud-init installs K3s and Helm and prepares the EBS-backed local storage class with a `Retain` reclaim policy. Follow the runbook to provision the backend first and tear it down after PROD. [Terraform runbook](../infra/terraform/run-instruction.md) · [S3 backend example](../infra/terraform/environments/prod/backend.hcl.example) · [ADR-0005](adr/0005-aws-region.md)

The AWS Guideline requires `Name`, `Owner=trainee-30255`, `Project=learnhub`, `Environment=prod` and `CostCenter=bjit-academy-ysd6-devops-cloud-final-project`, plus the Academy permissions boundary on project-created IAM roles. The approved allocation excludes a NAT gateway, Elastic IP and load balancer. [AWS tag audit #660782](https://redmine.bjitgroup.com/issues/660782)

## 12. Software Engineering Standards

Keep application source in `services/`, build each image from the repository root with separate build and runtime stages, and reuse pinned Python requirements and Node lockfiles. Use `refs #<id>` in commits and pull request titles. Merge changes through reviewed pull requests. Record architecture decisions and keep secrets and runtime artifacts out of the repository. [Git workflow](git-workflow-guideline.md)

## 13. CI/CD and Release Management

**Implemented DEV release path.** The manually dispatched release workflow selects images with source changes or saved digests missing from ECR. It applies service-specific checks and a Grype scan before publishing the selected images and uses the verified digests for the rest. The release manifest covers all eight images. The WSL2 runner checks DEV reachability, deploys through Helm, verifies the digests, and runs the learner smoke test. The WSL2 guest must be running to accept the job. [Release workflow](../.github/workflows/learnhub-deploy.yml) · [DEV digest deployment](https://github.com/mirakib/skillforge-lms/actions/runs/48725464350)

**Verified PROD release path.** For Checkpoint 2, an operator installed the DEV-verified release through Session Manager and verified the same eight image digests in PROD. Terraform defaults to this manual path. The optional GitHub Actions PROD job still expects a custom SSM document. Automatic PROD promotion and rollback verification are Checkpoint 3 work. [PROD deployment #660779](https://redmine.bjitgroup.com/issues/660779) · [ADR-0006](adr/0006-ci-aws-access.md)

## 14. Testing and Quality Assurance

The notification unit test checks event mapping and invalid input. The Compose smoke test covers the instructor-to-student journey, access boundaries and delayed notifications, with an optional local dependency recreation drill. The BRD records a prior local demo and sampled data path. These are checkpoint records; current runtime, performance and restore results require their own evidence. [Notification tests](../services/notifications/events.test.js) · [Smoke test](../tests/smoke.py) · [Local demo #659887](https://redmine.bjitgroup.com/issues/659887)

## 15. Observability and Reliability

**TBL-03 · Current health checks**

| Workload | Liveness and readiness behavior |
| --- | --- |
| Frontend | `/health/live` reports process health. The Helm chart probes the frontend and the smoke test checks ingress and the learner workflow. |
| Users and Courses | `/health/live` is independent of downstreams; `/health/ready` queries their own database. |
| Enrollments | Liveness follows the shared Python check; readiness queries the database and Users and Courses readiness with deadlines. Broker health is separate from the enrollment request path. |
| Notifications | Liveness checks the HTTP process; readiness requires active consumption and a MongoDB ping. When consumption is reconnecting, it returns `503`. |
| Dependencies | The StatefulSets probe PostgreSQL connectivity, authenticated MongoDB and RabbitMQ. |

The Helm chart configures startup, readiness and liveness probes. The December 11 PROD smoke record includes node CPU, memory and disk readings and per-container CPU and memory for all eight workloads. Structured log collection, an operator dashboard and alert delivery are later verification items. Measure successful learner probes divided by all eligible probes during the agreed operating window. The BRD proposes 99.0% availability and p95 ≤2 seconds for catalog and progress requests at ten concurrent users. [PROD headroom #660781](https://redmine.bjitgroup.com/issues/660781) · [BRD targets](01-brd.md#7-non-functional--enterprise-compliance-requirements)

## 16. Operations and Maintenance

EventBridge Scheduler starts PROD at 09:00 and stops it at 17:00 Asia/Dhaka on weekdays. The example schedule excludes December 16 and 25. Check instance and application health after restart and review spend twice a week. [Schedule configuration](../infra/terraform/environments/prod/schedules.tf) · [Schedule evidence #660780](https://redmine.bjitgroup.com/issues/660780) · [Cost audit #660782](https://redmine.bjitgroup.com/issues/660782)

The recovery plan calls for operating-day PostgreSQL and MongoDB backups to private S3 before shutdown. Restore both stores in isolation, verify representative records and record recovery time and the last recoverable data point. BRD `NFR-04` proposes recovery time ≤60 minutes and recovery point ≤24 hours. Data restore timing and retention remain open for verification.

## 17. Assumptions, Constraints, Dependencies, and Risks

The single-node allocation constrains availability and headroom. Reviewer network access and HTTPS configuration, the identity for automated PROD promotion, backup retention, the reporting day boundary and the measurement window remain review items. The WBS tracks the planned verification work and links to the responsible Redmine tasks. [WBS](02-wbs.md)

## 18. Technical Verification and Acceptance

The Checkpoint 2 records cover an isolated DEV rebuild from source, initial PROD provisioning and a follow-up Terraform plan, matching DEV and PROD release digests on December 11, and the PROD learner smoke test. The rebuild notes give the order for reprovisioning PROD. The engineering lead records acceptance. [DEV rebuild #660776](https://redmine.bjitgroup.com/issues/660776) · [PROD plan and rebuild notes #660784](https://redmine.bjitgroup.com/issues/660784) · [Checkpoint 2 evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_2_Evidence)

At Checkpoint 3, show approval-controlled promotion of the tested digests, rollback probe results and a delivered operational alert. At Checkpoint 4, show restored records with measured recovery, denied access checks, report validation and replay, attributable costs and operator handover evidence. [WBS](02-wbs.md)

## 19. Technical Deliverables and Handover

Submit this revision and its decision records with the Checkpoint 2 evidence. At Checkpoint 4, provide the final Technical Specification, decision records, Operations Runbook, Recovery Plan and Test Report, and Cost Report. The release declaration and cleanup proof follow the handbook's handover process. The receiving engineer should be able to rebuild the platform and follow the tested procedures. [Checkpoint 2 evidence #660785](https://redmine.bjitgroup.com/issues/660785) · [Final specification task #660845](https://redmine.bjitgroup.com/issues/660845)

## 20. Document and Change Governance

Version and date the specification in Git. Link decision records and update affected diagrams, requirements and verification evidence as designs change. The engineer submits material changes through the Redmine task and a reviewed pull request. The engineering lead records scope and acceptance decisions. Update the final specification to match the deployed platform and actual verification results.

## Appendices

| Reference | Location |
| --- | --- |
| A · Architecture and workflow | FIG-01–FIG-03 above link to editable Mermaid sources and rendered images. |
| B–E · Services, API, configuration and versions | §§6–11 link to service source and manifests, API contracts, and [environment names](../.env.example). |
| F · Architecture decision records | [ADR-0001 Service-owned stores](adr/0001-service-owned-stores.md) · [ADR-0002 Transactional notification outbox](adr/0002-transactional-notification-outbox.md) · [ADR-0003 Single-node K3s deployment](adr/0003-single-node-k3s-deployment.md) · [ADR-0004 Docker Hardened Images](adr/0004-docker-hardened-images.md) · [ADR-0005 AWS region](adr/0005-aws-region.md) · [ADR-0006 CI access to AWS](adr/0006-ci-aws-access.md) |
| G · Repository layout | Application in `services/`, database bootstrap in `infra/`, verification in `tests/`, and project documents in `docs/`. |
| H–I · Traceability and gaps | [Business requirements](01-brd.md) · [Checkpoint tasks and evidence](02-wbs.md) · [Open technical risks and decisions](#17-assumptions-constraints-dependencies-and-risks) |
| J · Glossary and references | [BRD glossary](01-brd.md#10-glossary-of-terms) · [WBS](02-wbs.md) · Academy guidelines listed in §2. |
