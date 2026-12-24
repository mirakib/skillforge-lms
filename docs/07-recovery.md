# LearnHub Recovery Plan and Test Report

**Version 1.0 · 24 December 2026 · Checkpoint 4**

| Control | Value |
|---|---|
| Scope | PROD application rollout, PostgreSQL, MongoDB, RabbitMQ and analytics recovery. DEV helps verify recovery without risking learner data. |
| Owner | LearnHub service owner and on-call operator. The platform operator owns AWS and K3s. The database or data owner approves a data restore and any cutover. |
| Acceptance | Target RTO **≤60 min** and RPO **≤24 h** for database recovery. Record observed timing and data reconciliation separately. |
| Evidence | [Recovery report #660844](https://redmine.bjitgroup.com/issues/660844) · [Checkpoint 4 evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_4_Evidence) · [Operator procedures](06-runbook.md#7-mitigation--remediation-procedures) |

## Recovery decisions

| Symptom | First action | Recovery path |
|---|---|---|
| Candidate fails DEV or PROD promotion verification | Read the failed job and inspect the current release record and live Argo state. Stop overlapping promotions. | If the record changed, verify the pipeline restored the previous record, Argo revision, digests and smoke results. Use the reviewed Git rollback if automatic recovery fails. |
| PROD stopped, wrong IP or broken verifier tunnel | Check schedule, EC2 instance ID and readiness. Resolve the current IPv4 and verify from an allowed network. | Start only in the approved window. For a replacement, update the GitHub instance ID and WSL tunnel target, then follow the rebuild procedure. |
| Database corruption, PVC loss or node loss | Preserve affected volumes and logs. Stop writes and choose the latest complete backup from before the suspected corruption. | Restore to an isolated compatible environment, verify, then authorize a controlled cutover. |
| Broker unavailable | Check broker readiness, queue counts and the PostgreSQL outbox. Preserve the existing broker volume. | Restore connectivity or restart the broker using the documented path. Reconcile enrollment records, outstanding messages and notification IDs. |
| Missing report or failed data job | Check the export Job, S3 cursor, retained CSV, Unity Catalog validation receipt, and Databricks load audit. | Retry the failed stage or replay the validated date. Rebuild into isolated tables if the published analytics state is suspect. |

## Backup and recovery inputs

| Component | Recovery source | Boundary |
|---|---|---|
| PostgreSQL 17 | `postgres/users_db.dump`, `postgres/courses_db.dump`, `postgres/enrollment_db.dump` | Recreate service roles and matching credentials. Restore into compatible empty databases before opening writes. |
| MongoDB 8 | `mongodb/notifications_db.archive.gz` | Restore `notifications_db` and its indexes. Confirm the service can authenticate and read the inbox. |
| RabbitMQ | StatefulSet, broker configuration, scoped credentials, retained broker data where available | The database backup excludes broker files. Pending PostgreSQL outbox rows can be republished. Published, undelivered messages on a lost broker disk require a recoverable broker store or reconciliation. |
| K3s and application | Terraform, reviewed GitOps records, ECR digests, secrets and schedule configuration | PROD `learnhub-local-retain` keeps volumes through claim deletion. Its data resides on the EC2 root disk and requires protection before instance termination or teardown. |
| Analytics | Private S3 `enrollments/date=YYYY-MM-DD/enrollments.csv`, validated Unity Catalog receipts and versioned jobs | Revalidate retained bytes before replaying. Build and reconcile in a separate schema before switching the dashboard. |

The PROD CronJob `learnhub-database-backup` runs weekdays at **16:15 Asia/Dhaka**, with holiday exclusions and a 35-minute job deadline. Its role uploads to `prod/YYYY-MM-DD/<job>-<pod-uid>/` in private S3 through the gateway. `manifest.json` lists all four files with sizes and SHA-256 digests. A scheduled **23 December** backup supplied the restore input. The **24 December** backup also produced its manifest at **16:15:38 Asia/Dhaka**. [Backup evidence #660834](https://redmine.bjitgroup.com/issues/660834) · [Backup decision](adr/0011-prod-backup-schedule-and-status.md)

## Recovery execution and measurement

1. **Declare and protect.** Record incident time, affected journeys, release and node. Freeze promotions. For possible corruption, quiesce writes and data jobs with incident-owner approval. Retain disks and private recovery evidence.
2. **Select and validate.** Establish the last recoverable timestamp. Download one approved manifest and its four objects to an encrypted operator location. Verify checksum and byte size before opening archives. [Exact restore commands](06-runbook.md#recover-postgresql-and-mongodb-from-backup)
3. **Restore and reconcile.** Use a fresh isolated target and compatible image versions. Recreate service roles, restore PostgreSQL and MongoDB, and confirm counts, fingerprints, indexes and migration versions. Keep test traffic separate.
4. **Verify service.** Run login, catalog, enrollment, learning and notification checks. Confirm node and datastore readiness, Argo state and telemetry. Agree on cutover and rollback before enabling customer writes. [Recovery gates](06-runbook.md#8-verification--recovery-criteria)
5. **Record the result.** RTO is elapsed time from declared failure to verified recovery. RPO is the age of the last recoverable data at failure. Also count missing, changed and unexpected records against the chosen baseline. For actual incidents include restore preparation, access and cutover time where applicable.

## Observed test results

| Drill | Measured result | Scope and limits |
|---|---|---|
| **PostgreSQL and MongoDB restore**, 23 Dec | **5 min 19.239 s RTO** through successful application verification. PostgreSQL RPO **4 h 10 min 55.6–56.6 s**. MongoDB RPO **4 h 10 min 54.6 s**. **166 matches**, zero missing, changed or unexpected records. | Isolated DEV-hosted runtime with fresh volumes. Artifacts were downloaded and verified before the timer. The baseline was sampled about four minutes after simulated failure. The result measures that baseline, including 163 application records and three migration-version rows. [Restore #660835](https://redmine.bjitgroup.com/issues/660835) |
| **RabbitMQ outage**, 23 Dec | Live DEV enrollment returned **HTTP 503** during the outage. Isolated same-image reproduction returned **201**, retained the outbox event, and delivered exactly one notification after restart. Broker returned healthy in **27.898 s** from confirmed stop. Application verification completed **33.150 s** after stop request. Catalog **32/32** passed in the isolated test. | Live test establishes interruption and recovery. Isolated test establishes delayed delivery for that event. The tests did not simulate loss of the broker disk. [Broker drill #660836](https://redmine.bjitgroup.com/issues/660836) |
| **PROD Courses rollback**, 21 Dec | Candidate readiness failed, previous replica kept serving, and the pipeline restored the previous record. Verified recovery in **about 2 min 52 s** after candidate verification failed. Public catalog **461 successful, 0 failed** during the drill. | Stateless change with the database and PVCs retained. The logged interval measures drill reachability. [Rollback workflow](https://github.com/mirakib/skillforge-lms/actions/runs/50766050981) |
| **Databricks replay and rebuild**, 24 Dec | Replayed one date twice, backfilled two dates and independently rebuilt three retained dates. **33 enrollments, 12 completions, 13 aggregate rows**, zero duplicate enrollments or mismatches. The eight-task run completed in **3 min 14 s**. | Isolated schemas. The published Gold snapshot was unchanged. Run time measures this data rehearsal. [Databricks run](https://dbc-9e65404d-a1d6.cloud.databricks.com/?o=7474645105769158#job/689492937800209/run/563407176027907) |

## Evidence and follow-up

- [Checkpoint 4 attachments](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_4_Evidence) contain the restore, broker and analytics drill reports. The linked issues hold run output and the supporting records. Store database archives, raw learner records and credentials in approved private locations.
- Monitor the Kubernetes Job, S3 manifest and Loki event independently. A healthy collector can miss a historical event. Treat a complete, checksum-verified manifest as the recovery input.
- Rehearse restoring from a freshly downloaded backup when measuring cold-start recovery. Recheck after changing PostgreSQL major version, storage class, broker persistence or backup format.
- Keep the previous healthy application release and the recovery data outside the teardown boundary until the client accepts the handover. Confirm authorization before deleting the account resources or state bucket.
