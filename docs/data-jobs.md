# LearnHub PROD data jobs

**Version 1.1 · 24 December 2026 · Verified with v1.0.0**

| Job | Schedule in Asia/Dhaka | Result |
|---|---|---|
| `learnhub-enrollment-export` | Weekdays at 15:30 | Immutable enrollment CSV in private S3, identical Unity Catalog file, successful Databricks validation |
| `learnhub-database-backup` | Weekdays at 16:15 | Three PostgreSQL dumps, one MongoDB archive, and an S3 manifest |

Both jobs use the configured holiday exclusions and run one Job at a time. Backup has a 35-minute deadline and can start up to five minutes late, leaving time before the 17:00 EC2 stop.

## Enable the AWS prerequisites

1. Set `enable_data_jobs = true` in the local PROD Terraform values. Generate a fresh plan. Expect the data-job ECR repository, two dedicated IAM roles, the job-role gateway grants, and in-place policy updates. Verify that the plan does not replace or restart EC2 before applying.
2. Create the Databricks token as a `SecureString` in Parameter Store at `/trainee-30255/learnhub/databricks-token`. The token user needs read/write access to the target volume and permission to run and inspect the validation job. Keep the token value out of Terraform, Git, and command output.
3. Build the image from `infra/data-jobs`. Authenticate to DHI for base image reads and use the authorized project **operator** role to publish the image to the `data_job_repository_url` Terraform output. Record the pushed SHA-256 digest and use the full digest reference in Helm.

The node role may assume the two job roles. The node credential broker validates each projected Kubernetes token with the K3s API and returns credentials only for the matching PROD service account. The Pods leave instance metadata access blocked. The backup role can upload to `prod/` in the backup bucket. The export role can access `enrollments/` in the raw bucket and read the single Databricks token parameter.

The S3 gateway carries the job uploads and still has scoped AWS-managed reads for ECR layers and SSM Agent artifacts. A gateway policy restricted to the three LearnHub buckets requires a separate, tested network path for those AWS dependencies.

## Prepare the PROD node and Databricks

1. Install `infra/data-jobs/credential-broker.py` as `/usr/local/lib/learnhub/credential-broker.py` (root-owned, mode `0755`). Install `infra/data-jobs/learnhub-data-job-credentials.service` in `/etc/systemd/system/` (root-owned, mode `0644`).
2. Set `AWS_REGION` and `ROLE_ARN_PREFIX` in the root-owned `/etc/learnhub/data-job-credentials.env`. The prefix is the enrollment export role ARN with the trailing `enrollment-export` removed. Run `sudo systemctl daemon-reload` and `sudo systemctl enable --now learnhub-data-job-credentials`. Check that `/run/learnhub-data-jobs/credentials.sock` is present and owned by root with group ID `65532`.
3. Create the private Unity Catalog target volume, such as `/Volumes/workspace/learnhub/raw`. In the `infra/data-jobs` directory, validate and deploy the bundle using an authenticated Databricks CLI. Record the resulting `learnhub-check-raw-day` job ID.

## Prepare read-only enrollment access

In PROD PostgreSQL, connect as the administrator to `enrollment_db` and run:

```sql
CREATE ROLE learnhub_enrollment_export LOGIN;
GRANT CONNECT ON DATABASE enrollment_db TO learnhub_enrollment_export;
GRANT USAGE ON SCHEMA public TO learnhub_enrollment_export;
GRANT SELECT (id, course_id, course_title, created_at, updated_at, completed_at)
  ON public.enrollments TO learnhub_enrollment_export;
```

Set the password interactively with `\password learnhub_enrollment_export` in `psql`. Store that password in the PROD Kubernetes Secret `learnhub-enrollment-export-db`, key `password`. The export runs in a read-only transaction and excludes learner names and IDs. Enabling the export changes the PostgreSQL client allowlist and rolls its single replica. Schedule the first enabled chart sync in an approved maintenance window.

## Configure and verify before switching

Set these values on a reviewed PROD Helm revision:

| Helm value | Required input |
|---|---|
| `dataJobs.enabled` | `true` |
| `dataJobs.image` | Published job image digest |
| `dataJobs.region` | `ap-southeast-1` |
| `dataJobs.excludedDates` | The same local calendar exclusions as the EC2 schedule |
| `dataJobs.enrollmentExport.bucket` | `trainee-30255-learnhub-s3-data-raw` |
| `dataJobs.enrollmentExport.fromUtc` | First included timestamp with a UTC offset |
| `dataJobs.enrollmentExport.databricksWorkspace` | HTTPS workspace origin |
| `dataJobs.enrollmentExport.databricksVolume` | `/Volumes/<catalog>/<schema>/<volume>` |
| `dataJobs.enrollmentExport.databricksTokenParameter` | `/trainee-30255/learnhub/databricks-token` |
| `dataJobs.enrollmentExport.databricksValidationJob` | Validation job ID |
| `dataJobs.databaseBackup.bucket` | `trainee-30255-learnhub-s3-backup` |
| Both `suspended` settings | Keep `true` for verification |

Use fresh Job names to exercise the suspended CronJobs:

```bash
sudo k3s kubectl -n learnhub-prod create job \
  --from=cronjob/learnhub-enrollment-export "export-check-$(date -u +%s)"
sudo k3s kubectl -n learnhub-prod create job \
  --from=cronjob/learnhub-database-backup "backup-check-$(date -u +%s)"
```

Run the export verification after 15:25 Dhaka time to check that day's cutoff. Export and backup pods skip weekends and configured holidays. Review resource headroom before running both jobs close together.

| Verify | Expected result |
|---|---|
| Export | Job log, S3 key, row count and SHA-256, identical Unity Catalog file, successful Databricks run ID |
| Backup | Job log, four objects and manifest, checksum and size entries, isolated restore check |
| Alerts | Job events in Loki, backup email delivery, and the PROD enrollment export failure rule |
| S3 path | The backup and export reached the intended private buckets through the gateway |

For an existing host migration, retire `/etc/cron.d/learnhub-database-backup` after the Kubernetes backup is verified. A fresh rebuild uses the Kubernetes schedule. In verified PROD both CronJobs are enabled; the host cron is retired. [Recovery procedures](07-recovery.md#backup-and-recovery-inputs) · [Monitoring job logs](monitoring.md#connect-the-prod-backup-status-source)

## Retry a failed export

- The S3 cursor advances after Unity Catalog matches the retained CSV and Databricks reports a successful validation run. The cursor stores the pending cutoff during upload. A retry sends the same S3 file for that cutoff.
- A new window includes a ten-minute overlap to capture late commits. Downstream merges should use enrollment ID and `updated_at` to collapse repeated rows across batches. Each CSV has at most one row per enrollment ID.
- If the Databricks validation job fails, fix the cause and repair that run before triggering the exporter again. The same batch uses the same Databricks idempotency token. Use the saved run ID from the export log.
- A failed backup can leave some uploaded objects under its unique job and pod prefix. A successful backup has a manifest listing all four files. Check Kubernetes Job status if the image could not start or the pod exceeded its deadline before writing a terminal event.
