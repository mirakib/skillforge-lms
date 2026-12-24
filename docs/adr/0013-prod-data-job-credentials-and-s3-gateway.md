# ADR-0013 · Separate PROD data-job identities and private S3 access

**24 December 2026 · Implemented**

| Aspect | Decision |
|---|---|
| **Context** | Kubernetes backup and export jobs need different AWS permissions. PROD is a single K3s node in the Academy account. Jobs must access private S3 without making the EC2 instance credentials available to pods. |
| **Options** | Use the EC2 role directly from each pod, provision static access keys, or use a local broker that validates Kubernetes identities before assuming dedicated short-lived AWS roles. |
| **Decision** | Run the credential broker on PROD under systemd. It validates the projected Kubernetes service-account token with K3s and uses the node's STS access to assume only the role mapped to that job identity. Pods use the broker's restricted Unix socket. |
| **Permission boundary** | Backup writes to the approved backup prefix under `prod/`. Export reads and writes the required raw prefix under `enrollments/` and reads one Databricks token `SecureString`. The exporter also uses a separate read-only PostgreSQL login covering the six export columns. |
| **Network and S3** | Use the S3 gateway and scoped role/prefix policy for project data. Preserve the policy's explicit AWS-managed read paths required for ECR layers and SSM artifacts. Restore uses separately authorized access. |
| **Consequences** | A replacement PROD node requires the broker service, its role mappings, and its socket to be installed before enabling the CronJobs. Role, S3 endpoint and Kubernetes policy must agree; diagnose the denied boundary before widening permissions. |

**Evidence** · [Security audit #660841](https://redmine.bjitgroup.com/issues/660841) · [Data-job IAM](../../infra/terraform/environments/prod/data-jobs.tf) · [S3 endpoint policy](../../infra/terraform/environments/prod/s3-endpoint.tf) · [Credential broker](../../infra/data-jobs/credential-broker.py) · [Operator guide](../06-runbook.md)
