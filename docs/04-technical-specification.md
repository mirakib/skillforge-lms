# LearnHub Technical Specification Document

**Version 3.0 · 24 December 2026 · Final as-built specification for v1.0.0**

| Document control | Details |
| --- | --- |
| Document ID and classification | `LH-TSD-01` · Internal to the private project |
| Prepared by and owner | Moshrekul Islam · trainee 30255 |
| Prepared for | BJIT Academy · DevOps & Cloud Engineering · YSD Batch 6 |
| Review and approval register | Engineering lead · reviewer name, decision and date pending |
| Revision history | 0.1 (7 Dec), initial baseline. 0.2 (14 Dec), platform verification. 2.0 (18 Dec), GitOps and monitoring. 3.0 (24 Dec), `v1.0.0`, operational recovery and implemented reporting. |
| Submission | [Final specification #660845](https://redmine.bjitgroup.com/issues/660845) · [Checkpoint 4 evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_4_Evidence) |

Keep project evidence within the private repository and Redmine project.

**Contents.** [Scope](#3-technical-scope) · [Requirements](#4-technical-requirements-and-constraints) · [Architecture](#5-solution-architecture) · [Application](#7-detailed-application-design) · [Security](#10-security-architecture) · [Deployment](#11-infrastructure-and-deployment-architecture) · [Operations](#16-operations-and-maintenance) · [Acceptance](#18-technical-verification-and-acceptance) · [Appendices](#appendices)

**Figures.** FIG-01 Application and environment architecture (§5) · FIG-02 Enrollment and notification sequence (§7) · FIG-03 Reporting flow (§8) · FIG-04 GitOps release flow (§13).

**Tables.** TBL-01 Technology versions (§6) · TBL-02 Service specifications (§7) · TBL-03 Health checks (§15).

## 1. Executive Summary

LearnHub delivers an instructor and learner web application with four APIs, service-owned PostgreSQL and MongoDB data, and RabbitMQ-backed notifications. DEV WSL and PROD EC2 each run single-node K3s with Helm rendered by Argo CD Core. Both environments verified **`v1.0.0`** with the same eight ECR image digests on 24 December. PROD operates private S3 backups and scheduled Databricks enrollment reporting. A shared Grafana Cloud stack evaluates monitoring from both environments. [Release declaration](09-release-declaration.md) · [Operations Runbook](06-runbook.md)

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

[Editable environment and AWS network diagram](diagrams/architecture-v1.drawio) shows DEV WSL, PROD EC2 and IAM/security groups, the S3 gateway, GitHub Actions and ECR, and Grafana Cloud.

Nginx serves the React single-page app and proxies same-origin `/api/*` requests to the APIs. It blocks `/internal/*` from browsers. Enrollments calls Courses for published content and course ownership and Users for a learner profile. RabbitMQ carries notification events. No service reads a database owned by another service, and cross-service IDs have no database foreign keys. Traefik routes browser traffic to the frontend Service when the chart's ingress is enabled. The shared PostgreSQL instance and single K3s node per environment each create a shared failure domain. [Nginx routing](../services/frontend/nginx.conf) · [Helm ingress](../infra/helm/learnhub/templates/ingress.yaml) · [Architecture decisions](#appendices)

## 6. Technology Stack

**TBL-01 · Declared baseline versions from manifests and image tags**

| Layer | Declared versions | Rationale and evidence |
| --- | --- | --- |
| Web | React 19.2.4, Vite 7.3.8, Nginx 1.30 default image | React handles the interface and Nginx serves it and routes APIs through one browser origin. [Frontend manifest](../services/frontend/package.json) |
| Python APIs | Python 3.13 image series, FastAPI 0.138.0, SQLAlchemy 2.0.45, Alembic 1.17.2 | Typed HTTP inputs, transactional writes and versioned schema evolution. [Pinned dependencies](../services/common/requirements.txt) |
| Notifications | Node.js 24 image series, Express 5.1.0, amqplib 0.10.9 | Runs the HTTP inbox and a long-lived RabbitMQ consumer. [Notifications manifest](../services/notifications/package.json) |
| Stores and broker | PostgreSQL 17.12 custom Debian build, MongoDB 8 series, RabbitMQ | Relational integrity, notification documents and asynchronous delivery. [Exact deployed pins](09-release-declaration.md#what-is-deployed) · [PostgreSQL decision](adr/0004-docker-hardened-images.md) |
| Platform | Compose for the local baseline, K3s `v1.37.3+k3s1`, Traefik and Argo CD Core `v3.6.6` in DEV and PROD. Helm `v4.3.3` on PROD. Terraform, EC2, private ECR, S3 and Session Manager for PROD. | The DEV bootstrap and PROD inputs declare platform versions. [DEV bootstrap](../infra/dev/bootstrap-k3s.sh) · [PROD inputs](../infra/terraform/environments/prod/prod.tfvars.example) |
| Release and deployment | GitHub Actions, private ECR, Trivy SBOMs and Argo CD Core. ApplicationSet reads environment release records and renders Helm. | The same verified digest set can be reconciled in both clusters. [Pipeline](../.github/workflows/pipeline.yml) · [ApplicationSet](../infra/gitops/applicationset.yaml) |
| Monitoring | Alloy, Node Exporter, kube-state-metrics and kubelet cAdvisor feed Grafana Cloud Prometheus and Loki. | The collectors run on each cluster and label signals by environment. [Monitoring runbook](monitoring.md) |
| Analytics | Private S3, Unity Catalog, Databricks Free Edition, serverless job execution, Delta and a private SQL dashboard | Retains original extracts and supports validated reruns, date backfills and recovery from raw. [Reporting decision](adr/0012-incremental-enrollment-reporting.md) · [Data-job setup](data-jobs.md) |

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

**FIG-03 · Implemented daily reporting flow**

```mermaid
flowchart LR
    DB[("Enrollment DB")] --> Export["PROD CronJob · 15:30"]
    Export --> S3[("Private S3 · immutable CSV")]
    S3 --> Volume[("Unity Catalog raw volume")]
    Volume --> Validate["Validator · checksum and row checks"]
    Validate --> Load["Databricks loader · 16:05"]
    Load --> Bronze --> Silver --> Gold --> Dashboard["Private dashboard"]
    Load -.-> Email["Failure email"]
```

[Editable Mermaid source](diagrams/learnhub-reporting-data-flow.mmd)

| Stage | Implementation |
|---|---|
| Extract | `learnhub-enrollment-export` runs at **15:30 Asia/Dhaka** on eligible weekdays. It reads six approved columns with a read-only PostgreSQL identity. A **15:25** cutoff and **10-minute overlap** capture incremental changes without exposing learner names or email addresses. |
| Retain and validate | Conditional S3 writes preserve each dated CSV. The exporter pushes the identical bytes to `/Volumes/workspace/default/learnhub_raw` and calls the validator. A passing job writes a dated receipt and allows the S3 cursor to advance. |
| Load and report | `learnhub-load-enrollments` runs at **16:05 Asia/Dhaka** on weekdays. Bronze deduplicates each batch, Silver retains the latest enrollment revision, and Gold aggregates counts by local date and course. The load audit records row counts and checksums. |
| Recover | Retry the failed stage or replay a validated date. Rebuild in isolated schemas from the retained bytes and reconcile all layers before changing the published reporting source. A tested missing batch failed and left the published Gold snapshot unchanged. |

[Export #660827](https://redmine.bjitgroup.com/issues/660827) · [Load #660829](https://redmine.bjitgroup.com/issues/660829) · [Reporting #660838](https://redmine.bjitgroup.com/issues/660838) · [Replay and rebuild #660839](https://redmine.bjitgroup.com/issues/660839)

## 9. API and Integration Specification

The same-origin API uses HTTP/JSON, bearer authentication on protected routes and role or ownership checks in the APIs. Route families are `/api/users`, `/api/courses`, `/api/enrollments` and `/api/notifications`. Current paths have no explicit API version. Representative contracts include `POST /api/enrollments` with `course_id`, `PUT /api/enrollments/{id}/lessons/{lesson_id}` and `GET /api/notifications`. FastAPI validates typed input and disables public OpenAPI endpoints. Standard outcomes include `401` for missing or invalid credentials, `403` for role denial, `404` for unavailable records and `503` for dependency failure. Enrollments limits downstream HTTP calls to two seconds each. Its current lookup converts upstream HTTP errors other than `404` to `503`. [Enrollment route definitions](../services/enrollments/main.py) · [Shared API configuration](../services/common/platform.py)

## 10. Security Architecture

**Application and cluster.** Signed, expiring JWTs, API role and ownership checks, salted password hashes, and Nginx rate limiting protect access. Application containers run as non-root. The chart uses cluster-internal Services and NetworkPolicies to limit access to the APIs, databases and broker. [NetworkPolicies](../infra/helm/learnhub/templates/network-policies.yaml) · [ADR-0004](adr/0004-docker-hardened-images.md)

**PROD access and secrets.** Use Session Manager for administration and the private K3s API verification connection. Operator ingress in the current setup uses HTTP from approved source ranges. The cluster API and datastore Services stay private. The node role reads the eight application `SecureString` parameters for the Kubernetes Secrets. GitHub holds the ECR publishing credentials, and DEV and PROD use scoped image pull identities. OIDC is documented as a future migration. [AWS access decision](adr/0006-ci-aws-access.md) · [Node IAM](../infra/terraform/environments/prod/iam.tf) · [Parameter seeding](../infra/prod/seed-parameters.py)

**Data-job boundary.** The host credential broker validates projected Kubernetes service-account tokens and uses STS to assume a role mapped to each job. Backup writes to its `prod/` prefix. Export reads and writes `enrollments/` and reads the one Databricks `SecureString`. Pods use the restricted Unix socket with metadata access blocked. The private S3 gateway policy includes the scoped job paths and the AWS-managed ECR layer and SSM artifact reads. [IAM and gateway decision](adr/0013-prod-data-job-credentials-and-s3-gateway.md) · [Terraform data jobs](../infra/terraform/environments/prod/data-jobs.tf)

## 11. Infrastructure and Deployment Architecture

**Local DEV.** The Compose baseline uses the tracked Dockerfiles and local `.env` settings. The Checkpoint 2 DEV environment runs single-node K3s in Ubuntu WSL2 with bundled Traefik and ServiceLB. `infra/dev/bootstrap-k3s.sh` prepares K3s. `infra/dev/deploy.sh` imports local images and installs the chart for a local-build deployment. The GitHub Actions release path supplies pinned ECR digests for DEV deployment. [Local startup](../README.md) · [DEV deployment guide](deployment.md#5-deploy-and-verify)

**Shared Helm chart.** The chart renders five Deployments for the frontend and four APIs, three StatefulSets for PostgreSQL, MongoDB and RabbitMQ, and a PostgreSQL bootstrap Job for a fresh install. The API and data Services stay inside the cluster. The frontend Ingress, image references, resource settings and storage class are configurable. Each stateful workload uses a persistent volume claim. [Chart](../infra/helm/learnhub/Chart.yaml) · [DEV values](../infra/helm/learnhub/values-dev.yaml) · [PROD values](../infra/helm/learnhub/values-prod.yaml)

**GitOps control path.** Each cluster runs Argo CD Core. The ApplicationSet reads its release record from `main`, renders the chart at the recorded `chart_revision` with environment values, and syncs the result. Self-healing is enabled and automatic pruning is disabled. The PROD verification runner uses the private API connection and resolves the public ingress address from `PROD_INSTANCE_ID` for smoke checks. A scheduled restart can change the address. A replacement requires updating the instance ID and tunnel target. [ApplicationSet](../infra/gitops/applicationset.yaml) · [Cluster and runner setup](argo-deployment.md#one-time-cluster-and-runner-setup)

**AWS PROD.** The `infra/terraform/bootstrap` stack creates a dedicated private, encrypted S3 state bucket from local state. The `infra/terraform/environments/prod` stack stores state in that bucket with S3 lock-file locking and uses the naming, network and K3s node modules. The stack provisions the VPC and security group, ECR repositories, project buckets, IAM, SSM configuration and EventBridge schedules. The node is one `t3a.medium` in Singapore (`ap-southeast-1`) with Standard CPU credits, IMDSv2 and a 30 GiB encrypted `gp3` root volume in the example configuration. Cloud-init installs K3s and Helm and prepares the EBS-backed local storage class with a `Retain` reclaim policy. Follow the runbook to provision the backend first and tear it down after PROD. [Terraform runbook](../infra/terraform/run-instruction.md) · [S3 backend example](../infra/terraform/environments/prod/backend.hcl.example) · [ADR-0005](adr/0005-aws-region.md)

The AWS Guideline requires `Name`, `Owner=trainee-30255`, `Project=learnhub`, `Environment=prod` and `CostCenter=bjit-academy-ysd6-devops-cloud-final-project`, plus the Academy permissions boundary on project-created IAM roles. The approved allocation excludes a NAT gateway, Elastic IP and load balancer. [AWS tag audit #660782](https://redmine.bjitgroup.com/issues/660782)

**Disposable environment teardown.** The current Terraform configuration permits removing project S3 contents and ECR images during destroy. Export the artifacts and evidence needed for handover before teardown. Destroy PROD and verify its state is empty while the S3 backend is still available, then destroy the bootstrap stack. [Teardown procedure](../infra/terraform/run-instruction.md#3-tear-down-prod) · [Project buckets](../infra/terraform/environments/prod/storage.tf) · [ECR repositories](../infra/terraform/environments/prod/ecr.tf)

## 12. Software Engineering Standards

Keep application source in `services/`, build each image from the repository root with separate build and runtime stages, and reuse pinned Python requirements and Node lockfiles. Use `refs #<id>` in commits and pull request titles. Merge changes through reviewed pull requests. Record architecture decisions and keep secrets and runtime artifacts out of the repository. [Git workflow](git-workflow-guideline.md)

## 13. CI/CD and Release Management

**FIG-04 · DEV verification, PROD promotion and rollback**

![Release flow through owner dispatch, DEV Argo sync and verification, PROD promotion, and recovery after a failed verification](diagrams/learnhub-release-flow.svg)

[Mermaid source for FIG-04](diagrams/learnhub-release-flow.mmd)

| Stage | Current behavior |
| --- | --- |
| **Plan and check** | Pushes and PRs run applicable CI checks. The owner manually dispatches a versioned release on `main`. Source changes and ECR availability determine the build set. |
| **Publish and verify** | Build commit-tagged images as needed. Reuse suitable digest-pinned images for unchanged services. Verify all eight in ECR, create the requested `vMAJOR.MINOR.PATCH` Git tag, and upload the manifest and eight CycloneDX SBOMs. |
| **Review a hold** | Dependency, source, secret and container scans default to enabled on manual runs. A threshold finding holds the candidate. The owner records `proceed` or `abort` with the held run ID and reason. |
| **Deploy DEV and promote PROD** | The owner dispatches `dev` or `dev-and-prod` from `main`. Take a recovery point, commit digest-pinned release values, and verify Argo sync, ready workloads, image identity and health. For `dev-and-prod`, a successful DEV verification opens the PROD job using the same verified release. A separate required reviewer depends on GitHub environment settings and needs its own approval evidence. |
| **Recover** | If verification fails after the release record changes, restore the previous record while the candidate remains current, then verify sync and smoke checks. A healthy previous release is required for rollback. |

[Entry workflow](../.github/workflows/pipeline.yml) · [Deployment workflow](../.github/workflows/deploy.yml) · [Release ADR](adr/0007-service-scoped-ci-and-release-evidence.md) · [GitOps ADR](adr/0008-argo-core-promotion-and-rollback.md) · [Operator instructions](argo-deployment.md)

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

Alloy sends DEV and PROD metrics and structured logs to Grafana Cloud with a cluster label. The operator dashboard compares workload readiness, node and container usage, catalog probes, API success, logs and backup events. Grafana rules cover workload and collector state, node readiness, CPU above 80%, API success below 99%, catalog failures and PROD backup status. The monitoring runbook records evaluation windows, pending periods, recipient setup and the DEV frontend drill. Review actual email delivery and effective log retention against the evidence tasks. [Operator dashboard](https://goldcobra3340.grafana.net/d/learnhub-operator) · [Monitoring runbook](monitoring.md) · [Alert drill #660806](https://redmine.bjitgroup.com/issues/660806)

The proposed learner SLO is **99.0%** for the public PROD catalog. The measurement uses 480 scheduled one-minute slots from 09:00 to 17:00 Asia/Dhaka. A pass requires HTTP 200 and a valid JSON array within five seconds. Checked historical responses and DEV rollback probes support separate checks. The full-window PROD rate belongs in #660808. BRD performance validation is a separate p95 ≤2 seconds target for catalog and progress at ten concurrent users. [Measurement method](service-level-target-and-signals.md#learner-availability) · [SLI #660808](https://redmine.bjitgroup.com/issues/660808) · [BRD targets](01-brd.md#7-non-functional--enterprise-compliance-requirements)

## 16. Operations and Maintenance

EventBridge Scheduler starts PROD at 09:00 and stops it at 17:00 Asia/Dhaka on weekdays. The example schedule excludes December 16 and 25. Check instance and application health after restart and review spend twice a week. [Schedule configuration](../infra/terraform/environments/prod/schedules.tf) · [Schedule evidence #660780](https://redmine.bjitgroup.com/issues/660780) · [Cost audit #660782](https://redmine.bjitgroup.com/issues/660782)

The PROD Kubernetes CronJob `learnhub-database-backup` runs at **16:15 Asia/Dhaka** on eligible weekdays, with a 35-minute deadline. It uploads three PostgreSQL dumps and one MongoDB archive through the S3 gateway and writes a manifest after successful upload. Alloy reads structured Job events. The legacy host cron is retired. The scheduled 23 December backup supplied the isolated recovery test, which restored service in **5m 19s** from a point **about 4h 11m** before simulated failure. The 24 December backup manifest was also verified. [Backup ADR](adr/0011-prod-backup-schedule-and-status.md) · [Recovery report](07-recovery.md)

## 17. Assumptions, Constraints, Dependencies, and Risks

The single-node allocation constrains availability and headroom. Verify reviewer access to the allowlisted ingress and update both the GitHub instance ID and verifier tunnel after EC2 replacement. Confirm effective Grafana log retention, the full-window external PROD SLI, the retained backup policy, and narrower CI publishing access with their owners. DEV exhibited intermittent API readiness failures in the first two `v1.0.0` attempts. The third attempt passed. [Release declaration](09-release-declaration.md) · [Security audit](https://redmine.bjitgroup.com/issues/660841)

## 18. Technical Verification and Acceptance

The Checkpoint 2 records cover an isolated DEV rebuild from source, initial PROD provisioning and a follow-up Terraform plan, matching DEV and PROD release digests on December 11, and the PROD learner smoke test. The rebuild notes give the order for reprovisioning PROD. The engineering lead records acceptance. [DEV rebuild #660776](https://redmine.bjitgroup.com/issues/660776) · [PROD plan and rebuild notes #660784](https://redmine.bjitgroup.com/issues/660784) · [Checkpoint 2 evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_2_Evidence)

| Checkpoint 3 evidence | Recorded result |
| --- | --- |
| Security hold and promotion | Run `49977990241` held for review. Decision run `49979847606` promoted `release-39` through successful DEV and PROD verification. [Decision and rollout](https://github.com/mirakib/skillforge-lms/actions/runs/49979847606) |
| Matching image digests | In the independently recorded `release-34` comparison, both Argo applications were Synced and Healthy and all eight workload image digests matched. [Verification run](https://github.com/mirakib/skillforge-lms/actions/runs/49560838609) |
| DEV bad release and rollback | The courses candidate failed readiness. The previous digest was restored and all **1,331** observed DEV catalog probes returned HTTP 200 during the drill. [Rollback #660799](https://redmine.bjitgroup.com/issues/660799) |
| Monitoring and demo | The Grafana dashboard and rules were published. The existing Checkpoint 3 evidence was submitted to the resolved demonstration task. Use the alert and SLI tasks for the supporting notification and measurement records. [Publishing run](https://github.com/mirakib/skillforge-lms/actions/runs/50233877787) · [Demo #660818](https://redmine.bjitgroup.com/issues/660818) |

| Checkpoint 4 evidence | Recorded result |
|---|---|
| Final application release | `v1.0.0` verification passed in DEV and PROD with eight matching digests. [Release declaration](09-release-declaration.md) |
| Recovery | Database restore passed the RTO/RPO targets with 166 matching records. PROD stateless rollback and broker recovery have separately scoped drill results. [Recovery report](07-recovery.md) |
| Security | Audit traced secret storage and encryption, network scope, workload identities and S3 access. Remaining access and retention items are recorded. [Security audit #660841](https://redmine.bjitgroup.com/issues/660841) |
| Daily reporting | Scheduled export and load verified, failure email received, replay/backfill/rebuild reconciled in isolated schemas. [Databricks recovery #660839](https://redmine.bjitgroup.com/issues/660839) |
| Cost | Two posted checks and a modeled monthly estimate are available. [Cost Report](08-cost-report.md) |

## 19. Technical Deliverables and Handover

The handover package includes the [ADR index](adr/README.md), [Operations Runbook](06-runbook.md), [Recovery Plan and Test Report](07-recovery.md), [Cost Report](08-cost-report.md), and [Release Declaration](09-release-declaration.md). Use the [Checkpoint 4 evidence page](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_4_Evidence) for drill attachments and review follow-up. Record live presentation, teardown and resource cleanup separately when they occur.

## 20. Document and Change Governance

Version and date the specification in Git. Link decision records and update affected diagrams, requirements and verification evidence as designs change. The engineer submits material changes through the Redmine task and a reviewed pull request. The engineering lead records scope and acceptance decisions. Update the final specification to match the deployed platform and actual verification results.

## Appendices

| Reference | Location |
| --- | --- |
| A · Architecture and workflow | FIG-01–FIG-04 above link to editable Mermaid sources and rendered images. |
| B–E · Services, API, configuration and versions | §§6–11 link to service source and manifests, API contracts, and [environment names](../.env.example). |
| F · Architecture decision records | [ADR-0001 Service-owned stores](adr/0001-service-owned-stores.md) · [ADR-0002 Transactional notification outbox](adr/0002-transactional-notification-outbox.md) · [ADR-0003 Single-node K3s deployment](adr/0003-single-node-k3s-deployment.md) · [ADR-0004 Docker Hardened Images](adr/0004-docker-hardened-images.md) · [ADR-0005 AWS region](adr/0005-aws-region.md) · [ADR-0006 CI access to AWS](adr/0006-ci-aws-access.md) |
| F · Release and operations decisions | [ADR-0007 Service-scoped CI](adr/0007-service-scoped-ci-and-release-evidence.md) · [ADR-0008 Argo CD Core](adr/0008-argo-core-promotion-and-rollback.md) · [ADR-0009 Grafana Cloud](adr/0009-grafana-cloud-monitoring.md) · [ADR-0010 Learner availability](adr/0010-learner-availability-probe.md) · [ADR-0011 Backups](adr/0011-prod-backup-schedule-and-status.md) · [ADR-0012 Reporting](adr/0012-incremental-enrollment-reporting.md) · [ADR-0013 Data-job IAM](adr/0013-prod-data-job-credentials-and-s3-gateway.md) |
| G · Repository layout | Application in `services/`, database bootstrap in `infra/`, verification in `tests/`, and project documents in `docs/`. |
| H–I · Traceability and gaps | [Business requirements](01-brd.md) · [Checkpoint tasks and evidence](02-wbs.md) · [Open technical risks and decisions](#17-assumptions-constraints-dependencies-and-risks) |
| J · Glossary and references | [BRD glossary](01-brd.md#10-glossary-of-terms) · [WBS](02-wbs.md) · Academy guidelines listed in §2. |
