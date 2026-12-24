# LearnHub Architecture Decision Records

**Version 1.0 · 24 December 2026 · Checkpoint 4**

| ADR | Decision |
|---|---|
| [0001](0001-service-owned-stores.md) | Service-owned datastores |
| [0002](0002-transactional-notification-outbox.md) | Transactional notification outbox |
| [0003](0003-single-node-k3s-deployment.md) | Single-node K3s in DEV and PROD |
| [0004](0004-docker-hardened-images.md) | Hardened application images and the PostgreSQL build exception |
| [0005](0005-aws-region.md) | Singapore as the AWS region |
| [0006](0006-ci-aws-access.md) | Separate AWS publishing, verification and operator access |
| [0007](0007-service-scoped-ci-and-release-evidence.md) | Service-scoped CI, manual release versions and verified ECR evidence |
| [0008](0008-argo-core-promotion-and-rollback.md) | Argo CD Core rollout and Git-based recovery |
| [0009](0009-grafana-cloud-monitoring.md) | Shared Grafana Cloud with separate collector and publishing credentials |
| [0010](0010-learner-availability-probe.md) | External PROD catalog availability measurement |
| [0011](0011-prod-backup-schedule-and-status.md) | Kubernetes-scheduled private S3 backups and recovery evidence |
| [0012](0012-incremental-enrollment-reporting.md) | Retained incremental exports and Databricks reporting |
| [0013](0013-prod-data-job-credentials-and-s3-gateway.md) | Scoped data-job roles and the S3 gateway |

[Final Technical Specification](../04-technical-specification.md) · [Operations Runbook](../06-runbook.md) · [Recovery Plan and Test Report](../07-recovery.md) · [v1.0.0 Release Declaration](../09-release-declaration.md) · [Handover documentation task #660845](https://redmine.bjitgroup.com/issues/660845)
