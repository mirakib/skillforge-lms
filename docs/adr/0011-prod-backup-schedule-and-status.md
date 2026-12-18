# ADR-0011 · PROD database backup schedule and status

**18 December 2026 · Backup upload exercised · Restore verification in Week 4**

| Aspect | Summary |
| --- | --- |
| **Context** | PROD uses local, EBS-backed database volumes and scheduled EC2 shutdown. Backups need enough time to upload off-node before the 17:00 Asia/Dhaka stop. |
| **Options** | Run a Kubernetes CronJob, schedule a backup on the EC2 host, or perform backups manually. |
| **Decision** | Use the recorded PROD host cron at 10:15 UTC (16:15 Asia/Dhaka), Monday through Friday, with configured holiday exclusions and a 35-minute timeout. It captures the PostgreSQL service databases and MongoDB notifications data and writes a manifest with each dated run under `prod/` in the private backup bucket via the S3 gateway endpoint. |
| **Access and signals** | Scope the node to backup-object uploads under `prod/` and use a separate restore-reader authorization. Wrap the backup command with the status emitter, which preserves its exit code and writes `started` and a terminal `succeeded` or `failed` event. Alloy reads the status file through a read-only mount and Grafana evaluates the events. |
| **Consequences** | The same host schedules the job and runs K3s. A failed or skipped host execution can leave a gap, so check the dated S3 manifest and collector health. Rebuilt hosts need the cron and wrapper setup restored. An uploaded backup is only an input to the isolated restore drill. |

The 17 December manual invocation uploaded three PostgreSQL dumps, one MongoDB archive, and the manifest. The captured cron configuration establishes the workday schedule.

**Evidence** · [Backup task #660834](https://redmine.bjitgroup.com/issues/660834) · [Backup status setup](../monitoring.md#connect-the-prod-backup-status-source) · [Status wrapper](../../infra/monitoring/backup-events.sh) · [S3 gateway rules](../../infra/terraform/environments/prod/s3-endpoint.tf)
