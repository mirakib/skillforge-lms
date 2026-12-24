# ADR-0011 · PROD database backup schedule and status

**18 December 2026 · Revised 24 December 2026 · Kubernetes backup and isolated restore verified**

| Aspect | Summary |
| --- | --- |
| **Context** | Single-node PROD stores database volumes on the EC2 root disk and normally stops at 17:00 Asia/Dhaka. A recoverable copy must leave the node before shutdown. |
| **Options** | Retain the original EC2 host cron, schedule backups in Kubernetes, or rely on manual dumps. |
| **Decision** | Replace host cron with the Helm-managed `learnhub-database-backup` CronJob. Run weekdays at **16:15 Asia/Dhaka** with holiday exclusions, a five-minute start deadline, a 35-minute job deadline, and concurrent scheduled runs forbidden. The old host cron remains retired. |
| **Recovery point** | Dump `users_db`, `courses_db`, `enrollment_db` and MongoDB `notifications_db`. Upload under `prod/YYYY-MM-DD/<job>-<pod-uid>/` in private S3. A completed manifest lists all four sizes and SHA-256 checksums. |
| **Access and signals** | A short-lived job role uploads to the allowed prefix over the S3 gateway. Restore uses approved reader access. Alloy collects Kubernetes job events, while the S3 manifest and Kubernetes Job record independently establish backup completion. |
| **Consequence** | The schedule depends on the single node and enough time before shutdown. A stale Grafana panel may reflect missed log collection. RabbitMQ queue contents require a separate recovery path. |

A **scheduled 23 December** backup supplied the isolated PostgreSQL/MongoDB restore. The drill reached verified application recovery in **5m 19s**, with a recovery-point age of roughly **4h 11m** and **zero mismatches across 166 compared records**.

**Evidence** · [Backup task #660834](https://redmine.bjitgroup.com/issues/660834) · [Restore task #660835](https://redmine.bjitgroup.com/issues/660835) · [CronJob templates](../../infra/helm/learnhub/templates/data-jobs.yaml) · [PROD Alloy log sources](../../infra/helm/monitoring/values-prod.yaml) · [Operator runbook](../06-runbook.md)
