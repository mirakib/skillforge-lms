# ADR-0012 · Retained enrollment exports and Databricks reporting

**24 December 2026 · Implemented and rehearsed**

| Aspect | Decision |
|---|---|
| **Context** | The client needs daily enrollment and completion counts by course. The reporting pipeline must preserve original extracts, avoid exposing direct learner identifiers and support recovery without querying the live database again. |
| **Options** | Query production PostgreSQL directly for reports, have Databricks pull from private S3, or push a minimal export to both private S3 and a Unity Catalog volume. |
| **Decision** | Use a PROD Kubernetes CronJob at **15:30 Asia/Dhaka** with a **15:25 cutoff**. Query six approved columns with a dedicated read-only PostgreSQL login. Keep the immutable per-date CSV in private S3. Push identical bytes to the private Unity Catalog volume using the workspace Files API, then invoke the validator through the Jobs API. |
| **Progress and validation** | Use a conditional S3 checkpoint and a ten-minute overlap to recover late commits. Advance the cursor after the retained bytes match and validation succeeds. The validator checks checksum, schema, timestamps, UUIDs, uniqueness and row count before writing a validation receipt. |
| **Reporting** | Run the Databricks loader at **16:05 Asia/Dhaka** on weekdays. Bronze deduplicates on batch date and enrollment ID. Silver keeps the latest version per enrollment ID. Gold aggregates enrollment and completion activity by local date and course. Load metadata tracks processed dates, hashes and counts. A private dashboard reads Gold. |
| **Consequences** | Files and job execution depend on the workspace and its scoped runtime token. A delayed export can miss the scheduled load and be picked up on a later run. Backfill and rebuild depend on correctly retained raw data and verified receipts. Use a separate recovery schema for a rebuild rehearsal. |

The 24 December drill replayed one date twice, backfilled two earlier dates, and rebuilt three days from retained raw. The rebuild reconciled **33 enrollments and 12 completions**, with no duplicate or mismatched enrollments in the tested data. The published Gold snapshot stayed unchanged during the isolated rehearsal.

**Evidence** · [Export #660827](https://redmine.bjitgroup.com/issues/660827) · [Loader #660829](https://redmine.bjitgroup.com/issues/660829) · [Reporting and failure email #660838](https://redmine.bjitgroup.com/issues/660838) · [Recovery #660839](https://redmine.bjitgroup.com/issues/660839) · [Databricks drill run](https://dbc-9e65404d-a1d6.cloud.databricks.com/?o=7474645105769158#job/689492937800209/run/563407176027907) · [Job source](../../infra/data-jobs) · [Operator guide](../06-runbook.md)
