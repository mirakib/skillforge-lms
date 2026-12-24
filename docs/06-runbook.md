# LearnHub Operations Runbook

## 1. Document Metadata & Control

| Control | Value |
|---|---|
| Service | LearnHub LMS · DEV WSL, PROD EC2, Grafana Cloud and Databricks |
| Tier / SLA | Academy pilot. **PROD catalog availability target ≥99.0% during scheduled service**. Contractual SLA and formal tier: `[OWNER_APPROVED_SLA_AND_TIER]`. |
| Owner team | LearnHub / BJIT Academy DevOps · repository owner `mirakib` |
| Primary on-call rotation | `[ON_CALL_ROSTER_URL]` · operational contact `moshrekul.islam@bjitacademy.com` |
| Escalation channel | `[INCIDENT_CHANNEL_OR_PHONE]` · record the incident in the [LearnHub Redmine project](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255) |
| Repository | [mirakib/skillforge-lms](https://github.com/mirakib/skillforge-lms) |
| Version / last reviewed | **1.1 · 2026-12-24 Asia/Dhaka** · verified release [v1.0.0](09-release-declaration.md) |
| Review cadence | At every change to deployment, permissions, schedule, alerting or data jobs. Proposed routine review monthly and after each SEV-1/2. |
| Handover | [W4-S4-T1 · #660843](https://redmine.bjitgroup.com/issues/660843) · review checklist in §10 |

## 2. Table of Contents

- [1. Document Metadata & Control](#1-document-metadata--control)
- [2. Table of Contents](#2-table-of-contents)
- [3. Service Overview & Critical Links](#3-service-overview--critical-links)
  - [Operator entry points](#operator-entry-points)
  - [Dependencies and daily schedule](#dependencies-and-daily-schedule)
  - [Verified operating baseline](#verified-operating-baseline)
- [4. Symptoms, Alerts & Severity Matrix](#4-symptoms-alerts--severity-matrix)
  - [Page classification](#page-classification)
  - [Alert to action map](#alert-to-action-map)
- [5. Pre-Flight Requirements & Access](#5-pre-flight-requirements--access)
  - [Shells, identities and prerequisites](#shells-identities-and-prerequisites)
  - [Secret and variable register](#secret-and-variable-register)
  - [Rebuild AWS and initialize the clusters](#rebuild-aws-and-initialize-the-clusters)
  - [Prepare GitOps, image pulls and the verifier](#prepare-gitops-image-pulls-and-the-verifier)
  - [Configure Grafana Cloud and verify ingestion](#configure-grafana-cloud-and-verify-ingestion)
  - [Create the Databricks workspace resources](#create-the-databricks-workspace-resources)
  - [Enable the two PROD CronJobs](#enable-the-two-prod-cronjobs)
  - [Release to DEV and promote to PROD](#release-to-dev-and-promote-to-prod)
- [6. Rapid Triage & Diagnostics (First 5 Minutes)](#6-rapid-triage--diagnostics-first-5-minutes)
  - [First five minutes at the console](#first-five-minutes-at-the-console)
  - [Metrics, logs and job evidence](#metrics-logs-and-job-evidence)
- [7. Mitigation & Remediation Procedures](#7-mitigation--remediation-procedures)
  - [Restore visibility or client access](#restore-visibility-or-client-access)
  - [Recover a failed release](#recover-a-failed-release)
  - [Retry export, validate a batch or rerun a backup](#retry-export-validate-a-batch-or-rerun-a-backup)
  - [Replay, backfill or rebuild Databricks](#replay-backfill-or-rebuild-databricks)
  - [Start or stop an environment](#start-or-stop-an-environment)
  - [Recover PostgreSQL and MongoDB from backup](#recover-postgresql-and-mongodb-from-backup)
  - [Decommission a disposable installation](#decommission-a-disposable-installation)
- [8. Verification & Recovery Criteria](#8-verification--recovery-criteria)
  - [Release, health and availability](#release-health-and-availability)
  - [Backup and analytics reconciliation](#backup-and-analytics-reconciliation)
- [9. Escalation Path & Communications](#9-escalation-path--communications)
  - [Stop conditions and contacts](#stop-conditions-and-contacts)
  - [Stakeholder update](#stakeholder-update)
- [10. Post-Incident Checklist & Maintenance](#10-post-incident-checklist--maintenance)
  - [Evidence and follow-up](#evidence-and-follow-up)
  - [Handover review checklist for task 660843](#handover-review-checklist-for-task-660843)

## 3. Service Overview & Critical Links

LearnHub learners browse courses, sign in and enroll. An unavailable frontend or catalog blocks discovery; an enrollment database or broker problem can interrupt enrollment or delay notifications even while the catalog stays green. A failed export or Gold load delays reporting independently of the learner site.

### Operator entry points

| Need | Open |
|---|---|
| Primary dashboards | [LearnHub Operator Dashboard](https://goldcobra3340.grafana.net/d/learnhub-operator) · [PROD and DEV uptime events](https://goldcobra3340.grafana.net/d/a8873a6ee2034d) |
| Log Explorer | [Grafana Explore](https://goldcobra3340.grafana.net/explore) → `grafanacloud-goldcobra3340-logs`. Metrics use `grafanacloud-goldcobra3340-prom`. |
| Alert definitions / delivery | [Live alert rules](https://goldcobra3340.grafana.net/alerting/list) · [versioned rules](https://github.com/mirakib/skillforge-lms/blob/main/infra/grafana/alerts.yaml) · [contact points](https://goldcobra3340.grafana.net/alerting/notifications) |
| CI/CD | [Build, release and deploy](https://github.com/mirakib/skillforge-lms/actions/workflows/pipeline.yml) · [publish monitoring](https://github.com/mirakib/skillforge-lms/actions/workflows/publish-monitoring.yml) |
| Data support | [Workspace jobs](https://dbc-9e65404d-a1d6.cloud.databricks.com/jobs?o=7474645105769158) · [private Gold dashboard](https://dbc-9e65404d-a1d6.cloud.databricks.com/dashboardsv3/01f1fded367f1ab1a7e61c28c41cf4ed/published?o=7474645105769158) |
| Architecture | [Technical specification](04-technical-specification.md) · [architecture diagram source](diagrams/architecture-v1.drawio) · [deployment records](https://github.com/mirakib/skillforge-lms/tree/main/infra/gitops/releases) |
| Distributed tracing | No tracing backend identified. Use UTC time, cluster, service, HTTP status and Kubernetes events to correlate. |
| Feature flags | No separate flag service identified. Reviewed Helm values and GitOps records control workload settings. |
| Status page | `[STATUS_PAGE_URL_IF_ASSIGNED]`. Use the incident channel and §9 update template until assigned. |

### Dependencies and daily schedule

| Component | Dependencies and impact |
|---|---|
| Frontend | Traefik → NGINX → `users`, `courses`, `enrollments`, `notifications` on HTTP 8000. A healthy frontend pod alone does not prove external reachability. |
| Users / Courses / Enrollments | PostgreSQL TCP 5432 · `users_db`, `courses_db`, `enrollment_db`. Enrollments also depends on Users/Courses and publishes notification events through its outbox and RabbitMQ. |
| Notifications | RabbitMQ TCP 5672 → notification consumer → MongoDB TCP 27017, `notifications_db`. Check consumer health and backlog when an enrollment exists but its notification is late. |
| Runtime | One K3s node per environment. PROD `t3a.medium`, 4 GiB; local retained volumes depend on the node. GitHub publishes ECR digests; Argo CD Core renders the Helm chart and reconciles from Git. |
| Monitoring | Alloy sends outbound Prometheus metrics and Loki logs to Grafana Cloud. Node Exporter measures Linux; kube-state-metrics measures Kubernetes objects; cAdvisor measures containers; Alloy probes the frontend **inside the cluster**. |
| Data | Read-only enrollment query → immutable private S3 CSV → identical Unity Catalog file → validation receipt → Bronze, Silver, Gold and load audit → daily dashboard. Backup uses separate dumps, bucket and role. |

| Time in Asia/Dhaka | Owner / event | What to check |
|---|---|---|
| 09:00 weekdays | AWS Scheduler starts PROD | EC2 status checks, SSM online, K3s Ready, current public IP and external smoke |
| 09:00 inclusive–17:00 exclusive | Catalog SLI | 480 one-minute slots on an eligible working day |
| 15:25 / 15:30 | Export cutoff / PROD `learnhub-enrollment-export` | One retained date partition, validator success, committed cursor |
| 16:05 weekdays | Databricks `learnhub-load-enrollments` | Processes validated dates missing from load audit. Its weekday schedule runs independently of the AWS holiday list. |
| 16:15 weekdays | PROD `learnhub-database-backup` | Four dump files and one manifest. Check a terminal event and the objects before shutdown. |
| 17:00 weekdays | AWS Scheduler stops PROD | Record any active recovery work before the stop. A manual start outside hours needs a named owner and stop time. |

AWS/Kubernetes configured exclusions at review include **2026-12-16 and 2026-12-25**. Update Terraform schedule, PROD data-job exclusions and `GRAFANA_PROD_EXCLUDED_DATES` together when the calendar changes.

### Verified operating baseline

| 24 Dec 2026 observation | Result |
|---|---|
| DEV | `learnhub-dev` Synced/Healthy at `60a3038f678152bc0a50e4136b34baee4722bc16`, release **`v1.0.0`**. The eight workload digests and functional smoke passed. DEV PVCs use `local-path`. |
| PROD | Same app revision and eight digests. EC2 `i-01c26f1dcec5dcf1a` in `ap-southeast-1`. Ingress `learnhub`, class `traefik`, wildcard host, port **80**. Resolve the public IP from EC2. |
| Data jobs | Both PROD CronJobs `SUSPEND=False` and node credential broker active at review. Validator `603913786901281`, loader `155838253290399`, schedule `UNPAUSED`, failure email configured. The 24 December receipt, successful load and backup manifest were verified. |
| Monitoring | Both clusters’ agents ready. DEV monitoring `e46db6522e7ca411b423d4be1cdcb548d8d4e790`; PROD `561f1d7873db05fe9e7f00771303ead1a081a550`. Publisher reported 2 dashboards and 32 rules. [Publishing run](https://github.com/mirakib/skillforge-lms/actions/runs/51328560267) |

These are point-in-time observations. Use §6 for current state. The publisher receipt confirms provisioning; check Grafana Explore for sample freshness and the mailbox for actual delivery.

## 4. Symptoms, Alerts & Severity Matrix

### Page classification

| Level | Declare when | Customer impact | Initial response objective¹ |
|---|---|---|---|
| **SEV-1** | Sustained in-window PROD catalog/ingress outage from an allowed network, all enrollment writes failing, suspected corruption, or failed rollback with continuing broad impact | Learners blocked or data at risk | Acknowledge within 5 min; page owner and incident commander immediately; updates every 15 min |
| **SEV-2** | One critical journey degraded, stalled rollout with old version serving, repeated backup/export failure threatening recovery or reporting deadline | Partial loss, delayed notifications or stale reports | Acknowledge within 15 min; engage domain owner; updates every 30 min |
| **SEV-3** | DEV-only failure, isolated scrape gap, informational backup event, or documented scheduled stop without customer impact | Development delay or visibility gap | Triage within one working hour; open a ticket if persistent |

¹ Proposed handover response times. The service owner confirms staffing and escalation coverage before treating them as commitments.

### Alert to action map

Grafana titles begin with **`DEV `** or **`PROD `**. Apply the suffixes below literally. PROD uses an operating-hours gate. Evaluation, the pending period and email grouping are separate delays. `noDataState=OK`, `execErrState=KeepLast`; silence in the inbox is insufficient to declare recovery.

| Title after environment prefix | Pending | First check / branch |
|---|---:|---|
| `frontend unavailable` | 3m | Traefik endpoints, frontend readiness, then external HTTP (§6). |
| `users unavailable` | 3m | Users rollout, `users_db`, auth Secret reference; test sign-in in DEV. |
| `courses unavailable` | 3m | Courses readiness and `courses_db`; probe catalog and inspect last promotion. |
| `enrollments unavailable` | 3m | `enrollment_db`, Users, Courses, RabbitMQ, then outbox. Preserve queued work. |
| `notifications unavailable` | 3m | Consumer logs, RabbitMQ consumers and MongoDB readiness. |
| `postgres unavailable` | 3m | `postgres-0`, PVC binding, disk space, startup events. Escalate to DBA before recovery. |
| `mongodb unavailable` | 3m | `mongodb-0`, PVC, memory pressure and notification impact. |
| `rabbitmq unavailable` | 3m | `rabbitmq-0`, PVC and consumer counts. Recheck backlog after recovery. |
| `Node CPU above 80%` | 5m | Five-minute CPU rate; find top pod, rollout overlap or concurrent jobs. |
| `Node Exporter metrics missing` / `Kubernetes state metrics missing` | 4m | Check exporter or kube-state pod, then Alloy and its write path. |
| `Kubernetes node is not ready` | 2m | Check EC2/WSL state, K3s service and node conditions. Rule depends on available state metrics. |
| `Catalog probe failed` | 2m | Check `probe_success`, frontend Service, Courses and an independent external request. |
| `API success below 99%` | 2m | Frontend Loki API responses over 15m, at least five classified responses, 2xx/3xx successful. Inspect status codes. |
| `Enrollment export failed` (PROD) | 0s | Inspect Job stage, S3 cursor, broker and validator run (§7). |
| `Database backup started` / `Database backup completed` (PROD) | 0s | Lifecycle emails; confirm matching Job/manifest. Backup contact suppresses resolved messages. |
| `Database backup failed` (PROD) | 0s | Identify failing init/upload container and last complete manifest; schedule safe retry. |

The three backup rules and export failure operate on five-minute log windows. An unscheduled Job or image-pull failure can produce no application event. Check `lastScheduleTime`, pod events and S3. Databricks sends its own **loader failure email** outside Grafana.

## 5. Pre-Flight Requirements & Access

### Shells, identities and prerequisites

| Terminal | Requirements | Safe check |
|---|---|---|
| Windows PowerShell / operator Bash | Git, Terraform compatible with repository `versions.tf`, AWS CLI v2, Session Manager plugin, Academy identity with MFA and correct Owner tag. Use approved office/VPN egress for PROD HTTP. | `aws sts get-caller-identity` · expected account `072262450408` |
| DEV WSL | Ubuntu with systemd, K3s, Bash, Git, curl, Python 3, jq, Docker for image builds; dedicated `learnhub-runner`. | `ps -p 1 -o comm=` and `sudo k3s kubectl get nodes` |
| PROD | EC2 instance profile, working SSM Agent, IAM access to start a session on the owned instance. Helm/K3s installed by cloud-init. | `aws ssm start-session --region ap-southeast-1 --target "$PROD_INSTANCE_ID"` |
| GitHub / DHI | Repo owner for release/security decisions; runner administrator for registration; DHI account with pull access; Git write for reviewed changes. | `gh api user --jq .login` and `gh auth status` |
| SaaS | Grafana stack policy/service-account admin for setup; viewer for incident checks. Databricks workspace/UC privileges to deploy jobs, administer the volume and create Delta tables. | `databricks current-user me --profile learnhub-30255` |

**Access failure:** use your assigned Academy login/MFA or approved temporary role session. Ask `[ACADEMY_AWS_ADMIN]`, `[GRAFANA_STACK_ADMIN]` or `[DATABRICKS_WORKSPACE_ADMIN]` for time-limited access. No shared break-glass identity is documented. Never send private keys, PATs, raw Secret YAML, database dumps or kubeconfigs to an incident channel. Use a private local directory (`umask 077`) and disable shell tracing.

**Operator setup in Bash**, from an authorized machine. Use a fresh checkout when local HEAD predates `main`.

```bash
git clone https://github.com/mirakib/skillforge-lms.git
cd skillforge-lms
git switch main
git pull --ff-only
git rev-parse HEAD
export AWS_REGION=ap-southeast-1
export AWS_DEFAULT_REGION="$AWS_REGION"
export AWS_ACCOUNT_ID=072262450408
export RAW=trainee-30255-learnhub-s3-data-raw
export BACKUP=trainee-30255-learnhub-s3-backup
export DBX=learnhub-30255
export VOL=/Volumes/workspace/default/learnhub_raw
test "$(aws sts get-caller-identity --query Account --output text)" = "$AWS_ACCOUNT_ID"
```

**Replacement machine identity:** configure the AWS operator profile in the shell where the commands run. The runner helpers invoke `/usr/bin/aws` under `bjit`; confirm that executable and that user’s private AWS configuration on WSL. Check `aws sts get-caller-identity` separately in Windows and WSL. The AWS console can open Session Manager even if the runner lacks this access.

### Secret and variable register

| Set in | Exact names | Meaning / scope |
|---|---|---|
| GitHub → Settings → Secrets and variables → Actions → Variables | `AWS_ACCOUNT_ID`, `AWS_REGION`, `DHI_USERNAME` | Assigned account above, Singapore, DHI username |
| Same → Secrets | `DHI_TOKEN`, `AWS_ECR_PUBLISH_ACCESS_KEY_ID`, `AWS_ECR_PUBLISH_SECRET_ACCESS_KEY` | DHI pull, existing Academy publisher key pair. The active workflow reads keys; optional Terraform OIDC settings do not authenticate this workflow. |
| Settings → Environments → `dev` | Variables `LEARNHUB_URL=http://127.0.0.1`, `LEARNHUB_ECR_AUTH_USER=bjit`; secret `DEMO_PASSWORD` | Same demo password as DEV workload Secret. Helper assumes the operator role with a pull-scoped session. |
| Environment `production` | Variables `PROD_INSTANCE_ID`, `PROD_AWS_AUTH_USER=bjit`; optional `LEARNHUB_URL` | Set the **new Terraform instance ID** after replacement. Leave URL empty for dynamic IP. Also change the verifier tunnel target. |
| Environment `grafana` | Secret `GRAFANA_SERVICE_ACCOUNT_TOKEN`; variables `GRAFANA_ALERT_EMAIL`, `GRAFANA_PROD_EXCLUDED_DATES` | Editor publisher, approved mailbox, space-separated local dates. |
| GitHub-managed | `GITHUB_TOKEN` | Workflow requests Actions read, release/GitOps contents write and statuses as needed. Configure `main` protection/environment rules to allow the intended workflow. |
| Each cluster `argocd` | Secret `learnhub-git`, key `sshPrivateKey` | Distinct read-only DEV and PROD repo deploy keys. Register **public** halves under repo Settings → Deploy keys. |
| Each cluster `monitoring` | `learnhub-grafana-cloud`, key `token` | DEV access policy `allo-dev`; PROD `alloy-prod`. Separate tokens, same two write scopes. |
| DEV runner / pull Secret | `~/.kube/learnhub-dev`, `~/.kube/learnhub-prod`; DEV Secret `learnhub-ecr-pull` | Restricted identities; registry credential expires. PROD pulls via kubelet provider and EC2 role. |
| PROD export | Kubernetes `learnhub-enrollment-export-db/password`; SSM `/trainee-30255/learnhub/databricks-token` | Dedicated read-only DB login; workspace-bound Files/Jobs PAT. No PAT in Helm. |

**Application secrets.** DEV source is a mode `0600` ignored `.env`; PROD source is SSM **SecureString** under `/trainee-30255/learnhub/`. Kubernetes Secret keys below apply in each app namespace.

| DEV variable | PROD parameter suffix | Kubernetes Secret / key |
|---|---|---|
| `JWT_SECRET` | `app/jwt-secret` | `learnhub-auth/jwt-secret` |
| `POSTGRES_ADMIN_PASSWORD` | `app/postgres-admin-password` | `learnhub-postgres-admin/password` |
| `USERS_DB_PASSWORD` | `app/users-db-password` | `learnhub-users-db/password` |
| `COURSES_DB_PASSWORD` | `app/courses-db-password` | `learnhub-courses-db/password` |
| `ENROLLMENTS_DB_PASSWORD` | `app/enrollments-db-password` | `learnhub-enrollments-db/password` |
| `MONGO_ADMIN_PASSWORD` | `app/mongo-admin-password` | `learnhub-mongo-admin/password` |
| `NOTIFICATIONS_DB_PASSWORD` | `app/notifications-db-password` | `learnhub-notifications-db/password` |
| `AMQP_PASSWORD` | `app/amqp-password` | `learnhub-broker/password` |
| `DEMO_PASSWORD` | DEV only | `learnhub-demo/password` |
| Optional named HTTPS ingress | `tls/certificate`, `tls/private-key` | `learnhub-tls/tls.crt`, `learnhub-tls/tls.key` |

Terraform maintains the nonsecret String `/trainee-30255/learnhub/deployment/config`. Restoring existing disks requires their matching credentials. Generating replacement passwords does not change existing database users.

### Rebuild AWS and initialize the clusters

**Cold-start order:** AWS → workload credentials and retained storage → GitOps baseline and healthy app databases → monitoring → Databricks → suspended data jobs → verification → schedules on. When ECR was emptied, complete the `publish-only` step before attaching Argo. When preserving business records, keep the replacement isolated until the database and raw-data recovery gates pass.

1. **Select the recovery path.** For retained learners, secure the backup, keys, raw objects, cursor, receipts, approved tfvars and state **outside the destruction boundary** before any change. With a truly empty environment, record the first eligible export timestamp and who approved starting with zero historical rows.
2. **Bootstrap** from repo root in PowerShell. Copy examples only when local inputs are absent. Preserve bootstrap local state for an existing backend.

```powershell
$boot = "infra/terraform/bootstrap"
$prod = "infra/terraform/environments/prod"
foreach ($p in "$boot/bootstrap.tfvars","$prod/prod.tfvars","$prod/backend.hcl") {
  if (!(Test-Path $p)) { Copy-Item "$p.example" $p }
}
aws sts get-caller-identity
```

Fill `aws_account_id`, `aws_region`, `operator_principal_arn`, `network`, `node`, `schedule`, `enable_data_jobs=true`. For this project the input file used `network.web_ingress_cidrs=["119.148.18.62/32","103.197.206.34/32","103.197.206.18/32"]`; reconfirm the source list with the Academy. The recorded amd64 provider URL was `https://s3.us-west-2.amazonaws.com/amazon-eks/1.37.1/2026-11-17/bin/linux/amd64/ecr-credential-provider` with SHA-256 `7eabc4509835479998d58456a2a55bda96f88285a0b9ee7eb988ce55d4cf44ea`. Use the approved amd64 AMI for Singapore, pinned K3s/Helm and matching ECR provider binary/checksum. Reconfirm availability before using the Dec 24 values `ami-0e4f0eb7047bced24`, K3s `v1.37.3+k3s1`, Helm `v4.3.3`. Review the [input template](https://github.com/mirakib/skillforge-lms/blob/main/infra/terraform/environments/prod/prod.tfvars.example). Supply approved `/32` sources for TCP **80/443**; there is no public Kubernetes API requirement. Retain the existing bucket/key `trainee-30255-learnhub-s3-iac-state` / `learnhub/prod/terraform.tfstate`, encryption and lockfile.

> **⚠️ WARNING:** Applying a saved plan changes the Academy account. Stop on unexpected EC2 replacement, bucket deletion, wider ingress, IAM change or unrecognized state. Review each new plan before applying.

```powershell
terraform "-chdir=$boot" init
terraform "-chdir=$boot" plan "-var-file=bootstrap.tfvars" "-out=bootstrap.tfplan"
terraform "-chdir=$boot" show bootstrap.tfplan
if ($LASTEXITCODE -ne 0 -or (Read-Host "Type APPLY BOOTSTRAP after reviewing this plan") -cne "APPLY BOOTSTRAP") { throw "Stopped before bootstrap apply" }
terraform "-chdir=$boot" apply bootstrap.tfplan
if ($LASTEXITCODE -ne 0) { throw "Bootstrap apply failed" }
$bucket = terraform "-chdir=$boot" output -raw state_bucket
terraform "-chdir=$prod" init "-backend-config=backend.hcl" "-backend-config=bucket=$bucket"
terraform "-chdir=$prod" plan "-var-file=prod.tfvars" "-out=prod.tfplan"
terraform "-chdir=$prod" show prod.tfplan
if ($LASTEXITCODE -ne 0 -or (Read-Host "Type APPLY PROD after reviewing this plan") -cne "APPLY PROD") { throw "Stopped before PROD apply" }
terraform "-chdir=$prod" apply prod.tfplan
if ($LASTEXITCODE -ne 0) { throw "PROD apply failed" }
terraform "-chdir=$prod" output
```

3. **Verify AWS.** Expect project state, backup and raw buckets, eight app ECR repositories plus `data-jobs`, node, scheduler, SSM and an S3 Gateway endpoint on the node route table. Its policy includes scoped AWS-managed ECR layer and SSM artifact reads. A prior design mentioning a release bucket is obsolete.
4. **Seed required SSM values** from operator Bash with the authorized identity. The helper reuses existing entries. Open the new node through Session Manager; use Bash on the node. [Session Manager access](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html)

```bash
python3 infra/prod/seed-parameters.py --region ap-southeast-1
export PROD_INSTANCE_ID="$(terraform -chdir=infra/terraform/environments/prod output -raw instance_id)"
aws ec2 wait instance-status-ok --instance-ids "$PROD_INSTANCE_ID"
aws ssm start-session --target "$PROD_INSTANCE_ID"
```

```bash
# PROD node
sudo cloud-init status --wait --long
sudo systemctl is-active k3s
sudo k3s kubectl get nodes,storageclass
sudo k3s kubectl -n kube-system rollout status deployment/traefik --timeout=180s
```

5. **Prepare a reviewed checkout on each node.** On private Git use a host-specific deploy key; generate on that host, install its `.pub` in GitHub, verify GitHub's SSH host fingerprint through the official listing, then clone. Use an empty checkout path. Keep the private half on its host. [GitHub SSH fingerprints](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)

```bash
umask 077
mkdir -p "$HOME/.ssh"
KEY="$HOME/.ssh/learnhub-argocd"
test ! -e "$KEY" && ssh-keygen -t ed25519 -N '' -f "$KEY"
cat "$KEY.pub"
# After registering that public key and verifying the host fingerprint
GIT_SSH_COMMAND="ssh -i $KEY -o IdentitiesOnly=yes" git clone \
  ssh://git@ssh.github.com:443/mirakib/skillforge-lms.git "$HOME/learnhub-ops"
cd "$HOME/learnhub-ops"
```

6. **DEV WSL** requires systemd as PID 1. Provision K3s, retained StorageClass and namespace. On a new install generate the nine independent values from `.env.example` in private storage; retain the demo password in the approved vault for GitHub. Use the exact Secret provisioning block in [Prepare the workload Secrets](https://github.com/mirakib/skillforge-lms/blob/main/docs/argo-deployment.md#prepare-the-workload-secrets). Its loop skips existing Secrets.

```bash
sudo bash infra/dev/bootstrap-k3s.sh
sudo k3s kubectl apply -f infra/helm/learnhub-local-retain.yaml
(umask 077; set -C; awk -F= '/^[A-Z_]+=$/{print $1}' .env.example |
  while read -r key; do printf '%s=%s\n' "$key" "$(openssl rand -hex 32)"; done > .env)
( set -euo pipefail
  sudo -v
  source ./.env
  ns=learnhub-dev
  sudo k3s kubectl create ns "$ns" --dry-run=client -o yaml | sudo k3s kubectl apply -f -
  while read -r secret key variable; do
    existing="$(sudo k3s kubectl -n "$ns" get secret "$secret" --ignore-not-found -o name)"
    test -z "$existing" || continue
    printf '%s' "${!variable:?Set the value in the private .env}" |
      sudo k3s kubectl -n "$ns" create secret generic "$secret" --from-file="$key=/dev/stdin"
  done <<'SECRETS'
learnhub-auth jwt-secret JWT_SECRET
learnhub-postgres-admin password POSTGRES_ADMIN_PASSWORD
learnhub-users-db password USERS_DB_PASSWORD
learnhub-courses-db password COURSES_DB_PASSWORD
learnhub-enrollments-db password ENROLLMENTS_DB_PASSWORD
learnhub-mongo-admin password MONGO_ADMIN_PASSWORD
learnhub-notifications-db password NOTIFICATIONS_DB_PASSWORD
learnhub-broker password AMQP_PASSWORD
learnhub-demo password DEMO_PASSWORD
SECRETS
)
sudo k3s kubectl -n learnhub-dev get secrets -o name
```

7. **PROD EC2** from its checkout: `sudo python3 infra/prod/deploy.py --prepare-secrets`. Verify `sudo k3s kubectl -n learnhub-prod get secrets -o name`. This step only prepares credentials. Before registering Argo on a fresh node, read the **baseline gate** below.

### Prepare GitOps, image pulls and the verifier

**Baseline gate.** Existing `main` already has two release records. Installing an ApplicationSet can immediately deploy those records. First confirm that all pinned digests exist, that the eight app Secrets and disk strategy are correct, and that PROD jobs are staged/suspended until their prerequisites exist. A completed S3/ECR teardown removes the historical image bytes. Rebuild via **`publish-only`** with a new unused version first. If old digests are missing, get a reviewed change establishing a recoverable baseline using the verified new manifest and exact chart revision; keep data jobs suspended. An empty cluster with an existing unhealthy desired record will fail pipeline preflight. Never bypass that check against a serving cluster.

> **⚠️ WARNING:** Bootstrap can immediately create or update workloads, run database initialization and start CronJobs. Use the staged PROD record on a fresh cluster; protect retained volumes and block learner traffic during data recovery.

```bash
# DEV WSL only, from host checkout
sudo bash infra/gitops/bootstrap.sh dev "$KEY"
sudo k3s kubectl apply -f infra/dev/runner-access.yaml
# PROD EC2 only, from its checkout
# sudo bash infra/gitops/bootstrap.sh production "$KEY"
```

1. **Runner.** GitHub → Settings → Actions → Runners → New self-hosted runner → Linux x64. In WSL create user `learnhub-runner`, download/verify the archive shown by GitHub, register as `learnhub-dev-wsl` with both labels `learnhub-dev,learnhub-prod-verify`. Install and start `svc.sh` as documented. [Exact registration and service commands](https://github.com/mirakib/skillforge-lms/blob/main/docs/deployment.md#55-wsl2-runner-setup-for-deployment-verification)
2. **Runner kubeconfigs.** DEV service account `learnhub-deploy` at `https://127.0.0.1:6443`; PROD `learnhub-verify` at `https://127.0.0.1:16443`. Make config files readable only by `learnhub-runner`. Use the issuing cluster’s CA; never copy its administrator kubeconfig. See the issuance block below.
3. **Registry and IP helpers.** From the WSL checkout install the two repo scripts. Authorize just those fixed, argument-free commands using `visudo`, with run-as user `bjit` or the configured AWS operator. [Exact sudoers rules and initial pull](https://github.com/mirakib/skillforge-lms/blob/main/docs/argo-deployment.md#prepare-the-wsl-verification-runner)

```bash
sudo install -o root -g root -m 0755 infra/dev/ecr-pull-password.sh /usr/local/sbin/learnhub-dev-ecr-password
sudo install -o root -g root -m 0755 infra/dev/prod-public-endpoint.sh /usr/local/sbin/learnhub-prod-public-endpoint
```

**Issue scoped kubeconfig on the corresponding cluster** with admin access, in a private directory. Set the three variables to the matching row above. Public registry/tunnel authentication and cluster authentication are separate.

```bash
# DEV defaults. On PROD use NS=learnhub-prod, SA=learnhub-verify, PORT=16443.
NS=learnhub-dev; SA=learnhub-deploy; PORT=6443
(
  set -euo pipefail
  umask 077
  sudo k3s kubectl -n "$NS" get sa "$SA" -o name
  out="$HOME/$NS.runner.kubeconfig"; test ! -e "$out"
  printf '{"apiVersion":"v1","kind":"Secret","metadata":{"name":"%s-token","annotations":{"kubernetes.io/service-account.name":"%s"}},"type":"kubernetes.io/service-account-token"}' "$SA" "$SA" |
    sudo k3s kubectl -n "$NS" apply -f - >/dev/null
  sudo k3s kubectl -n "$NS" wait "secret/$SA-token" --for='jsonpath={.data.token}' --timeout=60s >/dev/null
  sudo k3s kubectl -n "$NS" get secret "$SA-token" -o json |
    jq --arg ns "$NS" --arg sa "$SA" --arg url "https://127.0.0.1:$PORT" \
    '{apiVersion:"v1",kind:"Config",clusters:[{name:$ns,cluster:{server:$url,"certificate-authority-data":.data["ca.crt"]}}],users:[{name:$sa,user:{token:(.data.token|@base64d)}}],contexts:[{name:$ns,context:{cluster:$ns,user:$sa,namespace:$ns}}],"current-context":$ns}' > "$out"
)
```

Transfer the PROD file using `[APPROVED_ENCRYPTED_FILE_TRANSFER]`. On WSL `sudo install -d -o learnhub-runner -g learnhub-runner -m 0700 /home/learnhub-runner/.kube` then `sudo install -o learnhub-runner -g learnhub-runner -m 0600 "$HOME/$NS.runner.kubeconfig" "/home/learnhub-runner/.kube/$NS"`. Remove temporary private copies through the approved credential procedure. Rotate long-lived service-account tokens on handoff.

4. **PROD verifier tunnel.** From the operator’s WSL Bash, leave this session running during deployment. For persistent operation place the same command with the current instance ID in `learnhub-prod-kube-tunnel.service` running as the AWS operator, with `Restart=always`. It uses the AWS-managed forwarding document.

```bash
aws ssm start-session --region ap-southeast-1 --target "$PROD_INSTANCE_ID" \
  --document-name AWS-StartPortForwardingSession \
  --parameters '{"portNumber":["6443"],"localPortNumber":["16443"]}'
```

5. **DEV first pull.** Run in an accessible checkout **as the runner** with its own `HOME`; do not grant access to another user's private home. Refresh again when a fresh pod needs an expired registry credential.

```bash
export LEARNHUB_ECR_AUTH_USER=bjit
bash infra/dev/deploy-release.sh refresh-pull 072262450408.dkr.ecr.ap-southeast-1.amazonaws.com
k3s kubectl --kubeconfig ~/.kube/learnhub-dev -n argocd get applicationset learnhub-dev
k3s kubectl --kubeconfig ~/.kube/learnhub-prod -n argocd get application learnhub-prod
```

`Forbidden` for listing all PROD Argo applications or CronJobs is expected for the verifier. Read the **named** application or use an authorized node session for cluster-wide diagnostics.

### Configure Grafana Cloud and verify ingestion

1. Open the **goldcobra3340** stack → **Administration → Cloud access policies** (some menus group this under **Users and access**). Create two stack-scoped policies `allo-dev` and `alloy-prod`. Select **`metrics:write` and `logs:write`** on each. Open each policy → **Add token** → enter expiry and record rotation owner. [Grafana access policies](https://grafana.com/docs/grafana-cloud/platform/security-and-account-management/security-and-access/authentication-and-permissions/access-policies/create-access-policies/)
2. Open **Administration → Users and access → Service accounts → Add service account**. Create `learnhub-provisioning` with **Editor**, then **Add service account token**. Store in GitHub environment `grafana` as `GRAFANA_SERVICE_ACCOUNT_TOKEN`. Set `GRAFANA_ALERT_EMAIL=moshrekul.islam@bjitacademy.com` and `GRAFANA_PROD_EXCLUDED_DATES`. [Grafana service accounts](https://grafana.com/docs/grafana/latest/administration/service-accounts/)
3. Cloud Portal → select stack → **Prometheus** and **Loki** connection details. The chart uses `https://prometheus-prod-43-prod-ap-south-1.grafana.net/api/prom/push` with username `3862809` and `https://logs-prod-028.grafana.net/loki/api/v1/push` with username `1927072`. For a replacement stack change the chart endpoints/usernames, publisher stack URL, data source names and dashboard links in Git.
4. Run the block in **Bash** on DEV first, then PROD. Change `TARGET=prod` on EC2. Use a reviewed commit containing the Kubernetes Job log collector for PROD.

> **⚠️ WARNING:** Replacing a working token or monitoring revision can interrupt telemetry. Keep the previous token active until fresh samples arrive.

```bash
(
  set -euo pipefail
  TARGET=dev
  NS="learnhub-$TARGET"
  REVISION="$(git rev-parse HEAD)"
  sudo -v
  sudo k3s kubectl create ns monitoring --dry-run=client -o yaml | sudo k3s kubectl apply -f -
  read -rsp 'Alloy token for this cluster: ' token; printf '\n'
  test -n "$token"
  printf '%s' "$token" | sudo k3s kubectl -n monitoring create secret generic learnhub-grafana-cloud \
    --from-file=token=/dev/stdin --dry-run=client -o yaml | sudo k3s kubectl apply --server-side -f -
  unset token
  sed -e "s/__NAMESPACE__/$NS/g" -e "s/__VALUES__/$TARGET/g" -e "s/__REVISION__/$REVISION/g" \
    infra/gitops/monitoring.yaml | sudo k3s kubectl apply --server-side -f -
  sudo k3s kubectl -n argocd get application learnhub-monitoring -o wide
  sudo k3s kubectl -n monitoring get pods
)
```

5. GitHub → Actions → **Publish LearnHub Monitoring** → **Run workflow** → `main`. This publishes dashboards, contacts and rules. Alloy has its own Argo revision. Export and review manual dashboard edits before running the publisher again.
6. Grafana → Explore → Prometheus: `max by (cluster) (up{job="learnhub-node-exporter"})`. Expect two fresh `1` samples when both nodes are running. Loki: `{cluster=~"learnhub-(dev|prod)",service="frontend"}`. Check **Last 15 minutes** after a catalog request. Alerting → Contact points shows `LearnHub Operator Email` and `LearnHub Backup Email`. Coordinate before sending a real test email.

### Create the Databricks workspace resources

| Dependency | Action / pass condition |
|---|---|
| Workspace | Open `https://dbc-9e65404d-a1d6.cloud.databricks.com`. Authenticate the CLI operator separately from the exporter. |
| Raw volume | Catalog Explorer → `workspace` → `default` → Create → Volume → **Managed** → `learnhub_raw`. SQL alternative below. |
| Access | Job identity needs `USE CATALOG`, `USE SCHEMA`, read/write on the volume and permission to create/write its Delta tables. Runtime PAT identity needs file read/write and **Can Manage Run** on the validator. Dashboard viewers need warehouse access and `SELECT` on Gold. |
| Runtime token | Workspace user menu → Settings → Developer → Access tokens → Manage → Generate new token. Select Files and Jobs scopes where offered. Record expiry. In AWS Systems Manager → Parameter Store → Create parameter → Standard → **SecureString** `/trainee-30255/learnhub/databricks-token`. Apply Academy ownership tags. Enter the PAT into the protected value field. [Databricks PAT instructions](https://docs.databricks.com/aws/en/dev-tools/auth/pat) |

```sql
CREATE VOLUME IF NOT EXISTS workspace.default.learnhub_raw;
SHOW VOLUMES IN workspace.default;
```

```bash
# Operator, repo root
databricks auth login --host https://dbc-9e65404d-a1d6.cloud.databricks.com --profile learnhub-30255
databricks current-user me --profile learnhub-30255
databricks fs ls dbfs:/Volumes/workspace/default/learnhub_raw --profile learnhub-30255
(
  cd infra/data-jobs
  databricks bundle validate -t prod --profile learnhub-30255
  databricks bundle deploy -t prod --profile learnhub-30255 --var enrollment_load_schedule_status=PAUSED
  databricks bundle summary -t prod --profile learnhub-30255
)
databricks jobs list --name learnhub-check-raw-day --profile learnhub-30255
databricks jobs list --name learnhub-load-enrollments --profile learnhub-30255
```

- Record the **new job IDs**. Reuse the deployment identity/bundle root on repeat deployments to avoid duplicate jobs.
- **Jobs & Pipelines → `learnhub-load-enrollments` → Notifications → Edit → On failure**. Add the Academy mailbox. This live setting is outside `databricks.yml`; reconfirm after bundle deployment.
- **SQL → Dashboards → Create dashboard** for a replacement workspace. After the first load, use the two Gold queries below for daily enrollments/completions and date/course detail. Publish privately with the approved SQL warehouse and viewer credentials. For the original layout, import the retained dashboard `.lvdash.json` and verify dataset mappings. The bundled jobs and published dashboard have separate lifecycles.

```sql
SELECT activity_date, SUM(enrollments) AS enrollments, SUM(completions) AS completions
FROM workspace.default.learnhub_enrollment_gold GROUP BY activity_date ORDER BY activity_date;
SELECT activity_date, course_title, enrollments, completions
FROM workspace.default.learnhub_enrollment_gold ORDER BY activity_date DESC, course_title;
```

### Enable the two PROD CronJobs

1. Build the separate data-job image using the authorized **operator role**. The normal eight-image release excludes this image.

```bash
REPO="$(terraform -chdir=infra/terraform/environments/prod output -raw data_job_repository_url)"
TAG="sha-$(git rev-parse HEAD)"
REGISTRY="$(cut -d/ -f1 <<<"$REPO")"
REPO_NAME="$(cut -d/ -f2- <<<"$REPO")"
docker login dhi.io
aws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin "$REGISTRY"
docker build --platform linux/amd64 -t "$REPO:$TAG" infra/data-jobs
docker push "$REPO:$TAG"
aws ecr describe-images --repository-name "$REPO_NAME" --image-ids imageTag="$TAG" \
  --query 'imageDetails[0].imageDigest' --output text
```

2. On PROD install the credential broker. It checks projected K3s tokens and assumes `trainee-30255-learnhub-role-enrollment-export` or `trainee-30255-learnhub-role-database-backup`. Pods keep instance metadata access blocked.

```bash
sudo install -d -m 0755 /usr/local/lib/learnhub /etc/learnhub
sudo install -m 0755 infra/data-jobs/credential-broker.py /usr/local/lib/learnhub/credential-broker.py
sudo install -m 0644 infra/data-jobs/learnhub-data-job-credentials.service /etc/systemd/system/
printf '%s\n' 'AWS_REGION=ap-southeast-1' \
  'ROLE_ARN_PREFIX=arn:aws:iam::072262450408:role/trainee-30255-learnhub-role-' |
  sudo tee /etc/learnhub/data-job-credentials.env >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now learnhub-data-job-credentials
sudo stat -c '%F %g %n' /run/learnhub-data-jobs/credentials.sock
```

3. After the database and migrations are healthy, open the PROD administrator session over its local socket. Create the role **once**. Set its password interactively in psql and store the same value in the named Kubernetes Secret. Inspect grants on an existing role before rotating.

```bash
sudo k3s kubectl -n learnhub-prod exec -it postgres-0 -- sh -ec \
  'PGPASSWORD="$POSTGRES_PASSWORD" exec psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d enrollment_db'
```

```sql
CREATE ROLE learnhub_enrollment_export LOGIN;
GRANT CONNECT ON DATABASE enrollment_db TO learnhub_enrollment_export;
GRANT USAGE ON SCHEMA public TO learnhub_enrollment_export;
GRANT SELECT (id, course_id, course_title, created_at, updated_at, completed_at)
  ON public.enrollments TO learnhub_enrollment_export;
```

```text
\password learnhub_enrollment_export
\q
```

```bash
( set -e; sudo -v; read -rsp 'Export DB password: ' pw; printf '\n'; test -n "$pw"
  printf '%s' "$pw" | sudo k3s kubectl -n learnhub-prod create secret generic \
    learnhub-enrollment-export-db --from-file=password=/dev/stdin )
```

4. Review `infra/gitops/releases/production.json` → `values.dataJobs`. Set `enabled=true`, `image=REPO@sha256:…`, `region`, `excludedDates`, both child `enabled=true`, both `suspended=true`. Set `enrollmentExport.{bucket,fromUtc,databaseSecret,databricksWorkspace,databricksVolume,databricksTokenParameter,databricksValidationJob}` using the registry above. Set `databaseBackup.bucket` and `workSize=4Gi`. On a fresh installation choose `fromUtc` from the agreed recovery boundary. [Complete reference values](https://github.com/mirakib/skillforge-lms/blob/main/infra/gitops/releases/production.json)

> **⚠️ WARNING:** The first export-enabled chart sync changes PostgreSQL’s allowlist and restarts its single pod. Secure a recovery point, agree a maintenance window and check disk headroom first.

5. Sync the reviewed record. Exercise each Job separately using §7. Verify CSV, receipt, four dumps and manifest. If migrating from host cron, archive `/etc/cron.d/learnhub-database-backup` outside `/etc/cron.d` **after** the Kubernetes backup passes and before unsuspending the new schedule.
6. Set both `suspended=false` in the reviewed PROD record. Re-run `databricks bundle deploy` from above with `--var enrollment_load_schedule_status=UNPAUSED` and reconfirm the failure recipient. The validator runs on demand; only the loader has a Databricks schedule.

### Release to DEV and promote to PROD

> **⚠️ WARNING:** `dev-and-prod` changes live workloads after DEV passes. Check the window, previous healthy release and a restorable backup for stateful changes. A first release has no previous deployment to restore.

1. Owner opens **LearnHub CI and ECR Publishing → Run workflow → `main`**. Set `mode=build`, `version` to a **new** `vMAJOR.MINOR.PATCH`, `deployment=dev-and-prod`. Leave `review_run` and `review_reason` blank. Leave `dependency_scan`, `source_scan`, `secret_scan`, `image_scan` checked. `publish-only` prepares images; `dev` stops after DEV. A push or PR alone does not create a release.
2. Follow Plan → service checks → security/build → ECR verification → DEV preflight/promotion/verification → PROD preflight/promotion/verification. Download `learnhub-published-release`, inspect `release.json`, image digests and SBOMs. A green **held** run has not deployed.
3. On a hold, inspect the review artifact. Fix and rescan, or have the owner enter `mode=proceed|abort`, numeric `review_run` from `/actions/runs/<ID>` and `review_reason`. A runner ID identifies a machine. Keep `main` at the scanned source for `proceed`.
4. GitOps writes `dev.json` then `production.json`. The ApplicationSet checks Git every 45s. Argo renders Helm at `chart_revision`. DEV runs a functional smoke; PROD checks `/`, `/health/live`, `/api/courses/catalog`.
5. A failed candidate verification invokes rollback for that environment. A cancelled run or failed preflight does not guarantee a rollback. DEV may stay on the new version while PROD recovers. See §7.

**If publishing passed and DEV preflight failed**, check the current release first. A login 504 can occur when Users exceeds the frontend timeout. An enrollment 502 accompanied by a recent readiness 503 can indicate a temporarily unavailable Enrollments endpoint. Check Users, Courses, PostgreSQL and Enrollments health together, then rerun the existing workflow during the approved PROD window after DEV stabilizes. Use **Re-run failed jobs** for the existing tag. [Observed release attempts](09-release-declaration.md#known-issues-and-recovery-point)

```bash
gh workflow view pipeline.yml -R mirakib/skillforge-lms
gh run list -R mirakib/skillforge-lms --workflow pipeline.yml --limit 5
gh run view "${RUN_ID:?Set RUN_ID from the workflow URL}" -R mirakib/skillforge-lms
```

## 6. Rapid Triage & Diagnostics (First 5 Minutes)

### First five minutes at the console

Start the clock in UTC. On the node, open Bash and set `NS=learnhub-prod` on EC2 or `NS=learnhub-dev` on WSL.

```bash
NS=learnhub-prod
k() { sudo k3s kubectl "$@"; }
date -u '+%FT%TZ'
k get nodes
k -n argocd get application "$NS" -o wide
k -n "$NS" get deploy,sts,pods,pvc
```

| Minute | Check | Healthy / unhealthy → next action |
|---:|---|---|
| 0–1 | Time window, most recent workflow and desired release | One Ready node, correct revision, `Synced/Healthy`. Diverged after a rollout → inspect failed stage before restarting. |
| 1–2 | External HTTP from approved source versus in-cluster probe | Three routes return 200; catalog is a JSON array. External-only failure → public IP, source CIDR, Traefik and endpoints. |
| 2–3 | Events, dependency readiness, PVCs | Eight workloads ready, claims bound. `ImagePullBackOff` → registry digest/identity; `Pending` → storage/headroom; `CrashLoopBackOff` → previous logs. |
| 3–4 | Pressure, disk, CPU and job overlap | No disk/memory pressure. OOMKilled, full volume or overdue backup → identify resource consumer before taking action. |
| 4–5 | Unexpected traffic, throttling, credential failures or collector gap | `429` on login/register can be rate limiting; 401/403 can be auth or an IAM boundary. Confirm origin and telemetry freshness. |

```bash
# AWS operator terminal, from approved egress
IP="$(aws ec2 describe-instances --region ap-southeast-1 --instance-ids "$PROD_INSTANCE_ID" \
  --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)"
test -n "$IP" && test "$IP" != None || { echo 'No current public IP'; exit 1; }
ORIGIN="http://$IP"                 # DEV WSL uses http://127.0.0.1
for path in / /health/live /api/courses/catalog; do
  curl -sS --max-time 5 -o /dev/null -w "$path %{http_code} %{time_total}s\n" "$ORIGIN$path"
done
( set -o pipefail; curl -fsS --max-time 5 "$ORIGIN/api/courses/catalog" | jq -e 'type=="array"' )
```

```bash
# Selected node; k and NS from above
k -n "$NS" get ingress,svc,endpointslice
k -n "$NS" get events --sort-by=.lastTimestamp | tail -30
k -n "$NS" logs deploy/courses --since=10m --tail=80
k -n "$NS" get pod "${POD_NAME:?Set POD_NAME}" -o wide
k -n "$NS" logs "${POD_NAME:?Set POD_NAME}" -c "${CONTAINER_NAME:?Set CONTAINER_NAME}" --previous --tail=60
k top node
k top pods -A --sort-by=memory | head -16
df -h /var/lib/rancher/k3s
k -n "$NS" exec postgres-0 -- pg_isready -h 127.0.0.1 -d postgres
k -n "$NS" exec rabbitmq-0 -- rabbitmqctl list_queues name messages_ready messages_unacknowledged consumers
```

For private API timeouts check `systemctl status learnhub-prod-kube-tunnel` on WSL and SSM instance status. For healthy pods plus a public timeout, first compare current IP and the client's egress CIDR with the security group. Keep private ports closed.

### Metrics, logs and job evidence

Grafana Explore → Prometheus. Set **Last 30 minutes** and use Range to locate the first failing minute.

```promql
max by (cluster) (probe_success{job="learnhub-catalog-probe"})
```

```promql
100 * (1 - avg by (cluster) (rate(node_cpu_seconds_total{mode="idle",job="learnhub-node-exporter"}[5m])))
```

```promql
kube_deployment_status_replicas_available{namespace=~"learnhub-(dev|prod)"}
```

Grafana Explore → Loki. Set the time range around the incident and match the cluster and UTC timestamp.

```logql
sum by (status) (count_over_time({cluster="learnhub-prod",service="frontend",scope="api"} | json | __error__="" | status=~"[2-5].." [15m]))
```

```logql
{cluster="learnhub-prod",service=~"database-backup|enrollment-export"} | json | __error__=""
```

```bash
# PROD node
k -n learnhub-prod get cronjobs,jobs --sort-by=.metadata.creationTimestamp
k -n learnhub-prod get pods -l job-name="${JOB_NAME:?Set JOB_NAME}"
k -n learnhub-prod logs "job/${JOB_NAME:?Set JOB_NAME}" --all-containers=true --prefix=true
k -n argocd get app learnhub-monitoring -o wide
k -n monitoring logs deployment/learnhub-alloy -c alloy --since=15m --tail=80
```

**Backup shows days old?** Compare Kubernetes Job → S3 manifest → Loki `succeeded` event → pinned monitoring revision. The retired host-cron reader missed Kubernetes job events. Updating Alloy can leave a historical log gap. A current S3 object needs a complete, verified manifest to qualify as a recovery point.

## 7. Mitigation & Remediation Procedures

### Restore visibility or client access

**Use when** the cluster is healthy but a verifier, user or dashboard cannot reach it. **Owner:** platform on-call.

1. Recover the correct EC2 address with §6. Reconnect from an approved source. Confirm `PROD_INSTANCE_ID` in GitHub and in the WSL tunnel unit after replacement.
2. If the runner tunnel alone is stale, inspect its target and restart it on WSL. For stale logs, inspect the deployed monitoring SHA and Alloy errors. Fix token/collector configuration using §5.

> **⚠️ WARNING:** Restarting the verifier tunnel interrupts active Kubernetes verification. Check GitHub for an in-flight rollout, save the previous unit/target and coordinate before proceeding.

```bash
systemctl cat learnhub-prod-kube-tunnel
sudo systemctl restart learnhub-prod-kube-tunnel
systemctl is-active learnhub-prod-kube-tunnel
sudo -u learnhub-runner -H k3s kubectl --kubeconfig /home/learnhub-runner/.kube/learnhub-prod \
  -n argocd get application learnhub-prod
```

**Undo:** restore the previous known-good target/unit, `sudo systemctl daemon-reload`, restart and verify. For an Alloy regression, reapply the reviewed prior monitoring SHA from §5 and verify current samples. Reverting an obsolete instance ID or a revoked token cannot restore access; obtain the current replacement from its owner.

### Recover a failed release

**Use when** a promotion succeeded but verification failed. **Owner:** release owner. Read-only first:

```bash
gh run view "${RUN_ID:?Set RUN_ID from the workflow URL}" --repo mirakib/skillforge-lms --log-failed
git fetch origin main
git log -6 --oneline origin/main -- infra/gitops/releases/production.json
git show origin/main:infra/gitops/releases/production.json | jq '{release_tag,chart_revision,deployment}'
```

1. Allow the workflow to finish rollback and verify the **previous** record. It compares the candidate blob with the current record, restores prior file contents and waits for Argo and smoke checks. Missing previous record, concurrent newer release, cancellation or loss of access requires human review.
2. If rollback failed, freeze promotions, record the previous and current Git records and inspect actual Ready endpoints. The live cluster may be old, new or mixed. Check DEV independently. **First release with no previous record:** route to incident commander; repair the failed prerequisite and establish a verified baseline.
3. If the automatic rollback is exhausted, use a **single-file recovery PR** only after confirming the prior revision is compatible with current schemas and its images exist. Use a clean clone of `main`. Put the two commit IDs in the incident before changing Git.

> **⚠️ WARNING:** Merging a recovery record immediately reconciles PROD. A database migration may make the old application incompatible. Do not merge if a newer release has superseded the candidate.

```bash
git switch -c "incident/prod-rollback-$(date -u +%Y%m%d%H%M)" origin/main
P=infra/gitops/releases/production.json
GOOD='<VERIFIED_PREVIOUS_GIT_COMMIT>'
FAILED_BLOB='<FAILED_CANDIDATE_BLOB_SHA>'
test "$(git rev-parse "origin/main:$P")" = "$FAILED_BLOB" || exit 1
git restore --source="$GOOD" -- "$P"
git diff -- "$P"
# Inspect all eight images, chart revision, data jobs and ingress before committing
git add -- "$P"
git commit -m 'Restore verified PROD release record'
git push -u origin HEAD
gh pr create --base main --title 'Restore verified PROD release record' \
  --body 'See the incident record for candidate, recovery revision, compatibility and verification.'
```

**Undo / stop:** discard an unmerged recovery PR. If merged and recovery worsens impact, freeze writes if data integrity is uncertain. Reapply a separately verified record through a reviewed single-file change. Escalate rather than repeatedly reverting. `kubectl rollout undo` or `helm rollback` alone can be reversed by Argo self-heal.

### Retry export, validate a batch or rerun a backup

**Use when** a scheduled Job failed or no scheduled result exists. **Owner:** data on-call. Confirm it is an eligible workday, no active manual/scheduled Job exists, the node has space and enough time remains before 17:00. Check each controller and actual Jobs; a manually created Job is independent of CronJob concurrency controls.

```bash
sudo k3s kubectl -n learnhub-prod get cronjobs,jobs
sudo systemctl is-active learnhub-data-job-credentials
sudo stat /run/learnhub-data-jobs/credentials.sock
aws s3 cp s3://trainee-30255-learnhub-s3-data-raw/enrollments/_state/checkpoint.json - \
  --region ap-southeast-1 | jq '{through_utc,pending_utc}'
```

Run the AWS read as an authorized operator. A new export can legitimately have no cursor. The **15:25 Dhaka cutoff** selects the previous day if invoked early. A pending batch reuses its retained bytes. An already committed cutoff can legitimately log `skipped`.

| Failure | Action before retry |
|---|---|
| `ImagePullBackOff`, broker socket missing, AWS `AccessDenied` | Check exact digest, instance/ECR role, broker service, job service account, destination bucket prefix and gateway policy. |
| PostgreSQL rejects export | Verify role/password pair, six column grants and chart allowlist. Avoid granting table-wide write access. |
| Databricks 401/403 | Confirm workspace origin, PAT expiry/scopes, volume grants and validator run permission. Replace only the runtime `SecureString` through the vault procedure. |
| Existing validation run failed | Fix cause, repair the recorded run, then rerun exporter so the same idempotency token can complete. Check the receipt before cursor advancement. |
| Backup fails before upload finishes | Inspect `backup-prepare`, `backup-postgres`, `backup-mongodb`, `database-backup`. A directory without a verified manifest is ineligible for restore. |

> **⚠️ WARNING:** Retries read PROD databases, consume single-node resources and may start a billable data job. A successful export advances the cursor. Run one job at a time. Never modify the cursor or replace a retained CSV to force success.

```bash
# Operator CLI, only for a failed validation run with a fixed cause
databricks jobs repair-run "${FAILED_VALIDATOR_RUN_ID:?Set the failed run ID}" --rerun-all-failed-tasks --profile learnhub-30255
```

```bash
# PROD node, select exactly one CronJob
CJ=learnhub-enrollment-export       # or learnhub-database-backup
J="${CJ#learnhub-}-manual-$(date -u +%Y%m%d%H%M%S)"
sudo k3s kubectl -n learnhub-prod create job --from="cronjob/$CJ" "$J"
sudo k3s kubectl -n learnhub-prod get job "$J"
sudo k3s kubectl -n learnhub-prod logs "job/$J" --all-containers --prefix
# Recheck after the pod starts; on failure inspect events and individual containers
sudo k3s kubectl -n learnhub-prod describe job "$J"
```

**Undo / stop:** stop further retries if a checksum differs or the writer is still active. Preserve the pending cursor, failed prefix and logs. Restore the prior image/config through Git. A completed export remains a retained fact; resume forward from its verified checkpoint. Use a separate approved incident action for containment of an active runaway Job.

### Replay, backfill or rebuild Databricks

**Use when** raw validation passed but the scheduled report is missing/stale. **Owner:** data engineer. Record the current Gold totals and load audit before a write. Check marker `enrollments/_validated/YYYY-MM-DD.json`. A header-only, validated day may have zero rows.

```bash
DAY='<YYYY-MM-DD>'
DBX=learnhub-30255
VOL=/Volumes/workspace/default/learnhub_raw
LOAD_ID=155838253290399             # rediscover by name in a rebuilt workspace
databricks fs ls "dbfs:$VOL/enrollments/_validated" --profile "$DBX"
databricks jobs list-runs --job-id "$LOAD_ID" --limit 5 --profile "$DBX"
```

> **⚠️ WARNING:** A loader run merges Bronze/Silver and recalculates the entire Gold table in the target schema. A sequence of table writes is not a single cross-table transaction. Check concurrent runs and target schema before submission.

```bash
# Explicit date for replay/backfill. Leave batch_date empty for all validated, unprocessed dates.
request="$(jq -cn --argjson id "$LOAD_ID" --arg day "$DAY" --arg v "$VOL" \
  '{job_id:$id,job_parameters:{batch_date:$day,volume:$v}}')"
databricks jobs run-now --json "$request" --profile "$DBX"
```

- **Range backfill:** invoke the same command once per validated date, oldest first. Wait for `SUCCESS` and run §8 reconciliation after each. Bronze key is `(batch_date,enrollment_id)`; Silver keeps the newer `updated_at`; Gold groups by Dhaka activity date and course. Check counts after replay.
- **Missing volume/receipt, retained S3 raw available:** use an authorized operator to copy *the retained bytes*, compute the exact count/hash and rerun the validator for the same volume path. If a file already exists at the destination, compare hashes and stop on divergence. Do not fabricate a receipt.

```bash
( set -euo pipefail; umask 077
  tmp="$(mktemp -d)"; trap 'rm -f -- "$tmp/raw.csv" "$tmp/existing.csv"; rmdir "$tmp"' EXIT
  key="enrollments/date=$DAY/enrollments.csv"; file="$VOL/$key"
  aws s3 cp "s3://trainee-30255-learnhub-s3-data-raw/$key" "$tmp/raw.csv" --only-show-errors
  digest="$(sha256sum "$tmp/raw.csv" | cut -d' ' -f1)"
  rows="$(python3 -c 'import csv,sys; f=open(sys.argv[1],newline="",encoding="utf-8"); r=csv.reader(f); next(r); print(sum(1 for _ in r))' "$tmp/raw.csv")"
  databricks fs mkdir "dbfs:$VOL/enrollments/date=$DAY" --profile "$DBX"
  # Default copy refuses overwrite. Only accept an existing destination after comparing it.
  if ! databricks fs cp "$tmp/raw.csv" "dbfs:$file" --profile "$DBX"; then
    databricks fs cp "dbfs:$file" "$tmp/existing.csv" --profile "$DBX"
    cmp "$tmp/raw.csv" "$tmp/existing.csv"
  fi
  VALIDATE_ID=603913786901281       # rediscover after workspace rebuild
  args="$(jq -cn --argjson id "$VALIDATE_ID" --arg f "$file" --arg h "$digest" --arg r "$rows" \
    '{job_id:$id,job_parameters:{file:$f,sha256:$h,rows:$r}}')"
  databricks jobs run-now --json "$args" --profile "$DBX"
)
```

**Clean reconstruction:** in Databricks SQL create `CREATE SCHEMA workspace.<RECOVERY_SCHEMA>` and `CREATE VOLUME workspace.<RECOVERY_SCHEMA>.learnhub_raw` after substituting the approved unused identifier. Use a new authorized **catalog/schema/volume**, e.g. `/Volumes/workspace/<RECOVERY_SCHEMA>/learnhub_raw`. The loader derives output schema from the volume. Set `VOL` to the recovery volume and repeat the retained-byte upload/validator block for every date. The validator accepts absolute `/Volumes/...` paths, checks SHA-256, six headers, UUIDs, row count and duplicates, and writes receipts with the new absolute paths. Pass the same `volume` to the loader. Load each retained day, reconcile all layers and compare to the known snapshot before switching dashboard queries. [Historical replay/backfill/rebuild run](https://dbc-9e65404d-a1d6.cloud.databricks.com/?o=7474645105769158#job/689492937800209/run/563407176027907)

**Undo / stop:** leave the published schema/dashboard in place during reconstruction. If a production replay yields mismatches, pause further runs, record Delta history (`DESCRIBE HISTORY workspace.default.learnhub_enrollment_gold`), preserve raw and compare all four table versions with the data owner before any coordinated restoration.

### Start or stop an environment

**Use when** a scheduled start failed, an approved maintenance window begins, or a dedicated DEV guest needs a controlled stop. **Owner:** platform on-call. Inspect target ID, AWS account and active Jobs first. Confirm no competing scheduler action, backup or deployment is in progress.

> **⚠️ WARNING:** Stopping either single node takes down that entire environment, monitoring collectors and any in-flight jobs. Starting PROD incurs AWS usage; a stop/start can change its public IPv4. WSL shutdown may also remove the verifier for PROD.

```bash
# Operator Bash: select the one approved operation
aws ec2 describe-instances --instance-ids "$PROD_INSTANCE_ID" --query 'Reservations[].Instances[].[InstanceId,State.Name]'
# START:
aws ec2 start-instances --instance-ids "$PROD_INSTANCE_ID"
aws ec2 wait instance-status-ok --instance-ids "$PROD_INSTANCE_ID"
# STOP only when authorized, as a separate operation:
# aws ec2 stop-instances --instance-ids "$PROD_INSTANCE_ID"
# aws ec2 wait instance-stopped --instance-ids "$PROD_INSTANCE_ID"
```

```powershell
# Windows: identify the exact DEV distribution
wsl --list --verbose
# START: replace the name with the displayed DEV distribution
wsl --distribution "<DEV_DISTRO>" --exec systemctl is-active k3s
# STOP only when authorized:
# wsl --terminate "<DEV_DISTRO>"
```

**Undo:** reverse the one authorized operation; after start, re-resolve IP, verify SSM, K3s, both Argo apps, three external HTTP checks and next scheduled job. Restart the WSL verifier service if it did not reconnect.

### Recover PostgreSQL and MongoDB from backup

**Use when** data is missing/corrupt or the original node/PVCs were lost. **Owner:** DBA + incident commander. Select the latest *complete manifest before corruption*, agree the recovery point and preserve current disks. Quiesce writes and data jobs through a reviewed maintenance change before any production cutover. Helm rollback does not restore data.

**1. Download and verify away from the live node.** Use an authorized encrypted recovery host with AWS, Docker and sufficient disk. Keep dumps private. The manifest must contain the three named PostgreSQL dumps and the MongoDB archive.

```bash
aws s3 ls s3://trainee-30255-learnhub-s3-backup/prod/ --recursive | grep '/manifest.json$' | tail -10
PREFIX='<EXACT_PROD_DATE_JOB_AND_POD_PREFIX>'   # starts with prod/; omit trailing slash
umask 077
R="$(mktemp -d)"; export R
aws s3 cp "s3://trainee-30255-learnhub-s3-backup/$PREFIX/" "$R/" --recursive --only-show-errors
python3 - "$R" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
files = json.loads((root / "manifest.json").read_text())["files"]
expected = {"postgres/users_db.dump","postgres/courses_db.dump","postgres/enrollment_db.dump",
            "mongodb/notifications_db.archive.gz"}
if len(files) != 4 or {x["name"] for x in files} != expected:
    sys.exit("Unexpected manifest inventory")
for item in files:
    path = root / item["name"]
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != item["sha256"] or path.stat().st_size != item["bytes"]:
        sys.exit("Integrity failure: " + item["name"])
    print("OK", item["name"], item["bytes"])
PY
```

**2. Restore into empty isolated targets.** Use matching release images and PostgreSQL 17 tools. The following example creates two temporary containers on an encrypted recovery host, with networking disabled and no published ports. PostgreSQL restores under service role ownership. MongoDB is loopback-only inside its private container. Keep this host restricted to approved operators.

> **⚠️ WARNING:** Restores write real learner records. Execute only against the newly named isolated containers. Stop on any integrity, initialization or restore error. Keep PROD serving from its existing volumes until DBA acceptance.

```bash
(
  set -euo pipefail
  : "${R:?verify manifest and export R first}"
  REL=infra/gitops/releases/production.json   # check out the release compatible with this backup
  PGIMG="$(jq -er '.values.images.postgres' "$REL")"
  MGIMG="$(jq -er '.values.images.mongodb' "$REL")"
  registry="${PGIMG%%/*}"
  aws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin "$registry"
  docker pull "$PGIMG"; docker pull "$MGIMG"
  suffix="$(date -u +%Y%m%d%H%M%S)"; pg="lh-restore-pg-$suffix"; mg="lh-restore-mg-$suffix"
  printf 'Isolated targets: %s %s\n' "$pg" "$mg"
  POSTGRES_PASSWORD="$(openssl rand -hex 32)"; export POSTGRES_PASSWORD
  docker run -d --network none --name "$pg" -e POSTGRES_PASSWORD -e POSTGRES_USER=learnhub_admin "$PGIMG"
  docker run -d --network none --name "$mg" --entrypoint mongod "$MGIMG" \
    --bind_ip 127.0.0.1 --dbpath /data/db --wiredTigerCacheSizeGB 0.25
  ready=false
  for n in {1..60}; do
    if docker exec "$pg" pg_isready -h 127.0.0.1 -U learnhub_admin &&
       docker exec "$mg" mongosh --quiet --eval 'quit(db.runCommand({ping:1}).ok ? 0 : 1)'; then ready=true; break; fi
    sleep 2
  done
  "$ready" || exit 1
  for pair in users_db:learnhub_users courses_db:learnhub_courses enrollment_db:learnhub_enrollments; do
    db="${pair%:*}"; role="${pair#*:}"
    docker exec "$pg" sh -ec 'export PGPASSWORD="$POSTGRES_PASSWORD"; createuser -h 127.0.0.1 -U learnhub_admin "$1"; createdb -h 127.0.0.1 -U learnhub_admin -O "$1" "$2"' sh "$role" "$db"
    docker exec -i "$pg" sh -ec 'export PGPASSWORD="$POSTGRES_PASSWORD"; exec pg_restore -h 127.0.0.1 -U learnhub_admin --exit-on-error --no-owner --no-privileges --role="$1" -d "$2"' sh "$role" "$db" < "$R/postgres/$db.dump"
  done
  docker exec -i "$mg" mongorestore --host 127.0.0.1 --archive --gzip \
    --nsInclude 'notifications_db.*' --stopOnError < "$R/mongodb/notifications_db.archive.gz"
  docker exec "$pg" sh -ec 'export PGPASSWORD="$POSTGRES_PASSWORD"; psql -h 127.0.0.1 -U learnhub_admin -d enrollment_db -Atc "SELECT count(*) FROM public.enrollments"'
  docker exec "$mg" mongosh --quiet --eval 'db.getSiblingDB("notifications_db").notifications.countDocuments({})'
)
```

**3. Verify and decide cutover.** Compare counts/fingerprints for users, courses, enrollments and notifications against the backup-time baseline. Check owner roles, indexes, migrations, application login, catalog and enrollment read. Fresh service credentials must match database roles. For a replacement cluster keep external writes disabled while restoring into initialized empty service databases **before application migrations/write traffic**, use matching service roles and restore MongoDB into `notifications_db` with its database user. Have the DBA approve the replacement, then switch traffic and recheck §8. Record **RTO** from incident declaration to verified service and **RPO** as distance from incident time to the last recoverable data point. Prior isolated rehearsal observed **5m19s RTO and 4h11m RPO**; those are drill results.

**Undo:** discard or quarantine only the failed isolated target after review and select a different complete backup. For a production cutover preserve the old storage and note the first new write; switching back afterwards requires reconciliation and DBA sign-off. Keep the encrypted recovery data only through the approved retention window.

[Recovery Plan and Test Report](07-recovery.md) records the tested RTO, recovery-point age, record comparisons and scenario boundaries.

### Decommission a disposable installation

**Use when** the owner approved decommissioning and identified recovery material that must survive. **Owner:** platform + data + service owner. This procedure is separate from incident remediation.

1. Freeze dispatches and schedules, wait for active Jobs, export dashboards and job settings, archive backup manifests/dumps, raw CSVs, receipts and release manifests outside the environment. Confirm an independent restore works. Preserve bootstrap local state, backend location and reusable inputs in protected storage.
2. For DEV, stop the runner, remove its registration in GitHub, remove the cluster-specific deploy key and revoke its Alloy token **after** confirming the target environment. On a **dedicated disposable** K3s server only, uninstall K3s after data sign-off.

> **⚠️ WARNING:** K3s uninstall can remove local storage and cluster state. Never run this on a shared host or before copying required data.

```bash
# Dedicated DEV node only
sudo k3s kubectl get nodes,pv
# After confirming the dedicated DEV node and data sign-off:
# sudo /usr/local/bin/k3s-uninstall.sh
```

3. **AWS: destroy PROD first, bootstrap second.** Use the same AWS account, backend and input files as creation. Review every deletion, ECR repository and S3 bucket in the plan. Check separately managed SecureStrings, SaaS jobs/tokens and Grafana; Terraform does not own them.

> **⚠️ WARNING:** Applying the PROD destroy plan can delete EC2, local disks, ECR images, private raw exports and backups. Destroying bootstrap can permanently remove PROD remote-state history. Neither has an in-place undo.

```powershell
$prod = "infra/terraform/environments/prod"
$boot = "infra/terraform/bootstrap"
terraform "-chdir=$prod" plan -destroy "-var-file=prod.tfvars" "-out=prod-destroy.tfplan"
terraform "-chdir=$prod" show prod-destroy.tfplan
if ($LASTEXITCODE -ne 0 -or (Read-Host "After verifying independent recovery, type DESTROY PROD") -cne "DESTROY PROD") { throw "Stopped before PROD destroy" }
terraform "-chdir=$prod" apply prod-destroy.tfplan
if ($LASTEXITCODE -ne 0) { throw "PROD destroy failed; stop here." }
$remaining = terraform "-chdir=$prod" state list
if ($LASTEXITCODE -ne 0 -or $remaining) { throw "PROD state could not be confirmed empty." }
# Continue only after successful apply and empty PROD state
terraform "-chdir=$boot" plan -destroy "-var-file=bootstrap.tfvars" "-out=bootstrap-destroy.tfplan"
terraform "-chdir=$boot" show bootstrap-destroy.tfplan
if ($LASTEXITCODE -ne 0 -or (Read-Host "Type DELETE STATE HISTORY after separate approval") -cne "DELETE STATE HISTORY") { throw "Stopped before backend deletion" }
terraform "-chdir=$boot" apply bootstrap-destroy.tfplan
terraform "-chdir=$boot" state list
```

> **⚠️ WARNING:** Retiring SaaS can erase job history, dashboards, rules and retained analytics. Back up definitions and data first and obtain separate owner approval for each shared service.

4. If retiring SaaS too: pause loader, export dashboard JSON, preserve validated volume data separately, and inventory exact job IDs and tables. For approved bundle retirement use `databricks bundle destroy -t prod --profile learnhub-30255` from `infra/data-jobs`; inspect the interactive preview. Remove only approved LearnHub dashboard/volume/table objects in Catalog Explorer and Dashboards. In Grafana remove only LearnHub rules, contacts and dashboards after archiving. Finally revoke PAT, publisher token, both Alloy tokens, deploy keys and related GitHub/SSM secrets. Do not delete a shared workspace, stack or Academy account.
5. **Verify:** empty PROD/bootstrap state; compare AWS inventory and bills to expected retained items, confirm no active workflows or SaaS schedules. **Recovery:** recreate from §5 and restore preserved external material. Empty Terraform state alone does not prove a zero AWS bill.

## 8. Verification & Recovery Criteria

### Release, health and availability

| Gate | Pass condition |
|---|---|
| Release identity | Git record and Argo match the intended `deployment` annotation and `chart_revision`; all eight workload template digests match; images are ready. A later GitOps commit SHA may differ from chart revision. |
| Capacity and app | Node Ready, five Deployments and three StatefulSets at desired readiness, claims bound, no new restart loop or pressure across a proposed 10-minute incident soak. |
| User path | `/`, `/health/live`, `/api/courses/catalog` return 200 from an allowed client. Catalog parses as an array. Functional DEV smoke passes. For PROD writes use only an approved test account and record any generated data. |
| Alert recovery | Observe the relevant pending period plus two healthy samples; check firing state clears and service email resolves. Backup lifecycle emails use separate started/completed/failed events. |
| Monitoring | Both expected collectors report recent samples in their operating window. Verify independent HTTP and data integrity before closing a telemetry-only incident. |

```bash
# Node admin in a matching checkout, with k and NS from §6
target=production; test "$NS" = learnhub-prod || target=dev
git show "origin/main:infra/gitops/releases/$target.json" | jq -r '.values.images|to_entries[]|[.key,.value]|@tsv' | sort
k -n "$NS" get deploy,sts -o json |
  jq -r '.items[] | .metadata.name as $n | .spec.template.spec.containers[] | [$n,.image]|@tsv' | sort
k -n argocd get app "$NS" -o json |
  jq '{deployment:.metadata.annotations["learnhub.io/deployment"],revision:.status.sync.revision,sync:.status.sync.status,health:.status.health.status}'
```

**Report the SLI with a denominator.** Eligible window 09:00 inclusive–17:00 exclusive Dhaka = 03:00–11:00 UTC. The agreed external probe checks one catalog request per minute, HTTP 200 and a valid JSON array within five seconds, per the [SLI collection and calculation procedure](service-level-target-and-signals.md). Count the first eligible observation per slot. Missing observations stay in the denominator.

```text
eligible = good + failed + missing
SLI (%) = 100 × good / eligible
Full day: 480 eligible slots; at least 476 good to meet 99.0%.
```

Preserve dated CSV/query export, source vantage, UTC window and calculator output. An internal Alloy probe cannot prove external ingress. A 60- or 150-minute sample must be labeled with its actual denominator. The API-success alert is a separate traffic-based ratio; sparse traffic does not prove 100% availability.

### Backup and analytics reconciliation

| Stage | Required proof |
|---|---|
| Backup | Kubernetes Job completed, final S3 manifest and four expected files, sizes and SHA-256 match. Prove restorability with isolated reads periodically. |
| Export | `succeeded` event with key, rows, checksum and validator run ID; S3 cursor committed through cutoff. Same bytes in Unity Catalog and `_validated/<date>.json` present. |
| Loader | Databricks run `SUCCESS`, audited row count equals same-day Bronze count, no duplicate Bronze keys or Silver enrollment IDs. |
| Gold | Total enrollments equals Silver rows; total completions equals Silver records with `completed_at`. Check dashboard date/course totals and warehouse refresh time. |

```sql
SELECT batch_date, row_count, source_sha256, loaded_at
FROM workspace.default.learnhub_enrollment_load_batches ORDER BY batch_date DESC LIMIT 10;
SELECT batch_date, COUNT(*) AS bronze_rows FROM workspace.default.learnhub_enrollment_bronze
GROUP BY batch_date ORDER BY batch_date DESC;
SELECT batch_date,enrollment_id,COUNT(*) FROM workspace.default.learnhub_enrollment_bronze
GROUP BY batch_date,enrollment_id HAVING COUNT(*)>1;
SELECT enrollment_id,COUNT(*) FROM workspace.default.learnhub_enrollment_silver
GROUP BY enrollment_id HAVING COUNT(*)>1;
SELECT COUNT(*) AS enrollments, COUNT(completed_at) AS completions FROM workspace.default.learnhub_enrollment_silver;
SELECT SUM(enrollments) AS enrollments, SUM(completions) AS completions FROM workspace.default.learnhub_enrollment_gold;
```

## 9. Escalation Path & Communications

### Stop conditions and contacts

| Order | Role / contact | Escalate when |
|---:|---|---|
| 1 | Primary on-call `[ON_CALL_ROSTER_URL]` | Any actionable alert; establish scope, UTC start, intended operating window and external impact. |
| 2 | LearnHub service owner `mirakib` / Academy mailbox | PROD release verification fails, user impact confirmed, recovery point unknown, or DEV/PROD version comparison unexplained. |
| 3 | Platform/IAM `[ACADEMY_AWS_ADMIN]`; DBA `[DBA_CONTACT]`; analytics `[DATABRICKS_WORKSPACE_ADMIN]`; observability `[GRAFANA_STACK_ADMIN]` | SCP/boundary denial, host/storage risk, checksum mismatch, expired provider access, wrong job owner or uncertain data integrity. |
| 4 | Engineering manager / incident commander `[INCIDENT_COMMANDER_CONTACT]` | SEV-1 immediately, production rollback fails with continuing impact, proposed destructive restore, or customer-facing communication required. |

**Stop and escalate immediately** on unexpected account/cluster, missing baseline for a destructive action, conflicting simultaneous release, suspect credential exposure, repeated failed restore or an unreconciled Gold result. Capture the error code, resource name, time and request/run ID. Never paste the credential or learner row.

### Stakeholder update

```text
[SEV-__] LearnHub [DEV/PROD/DATA] — [investigating/mitigating/recovered]
Started [UTC] / [Asia/Dhaka]. Users affected: [journey, scope, observed rate].
Last good [time, release or batch]. Current evidence [probe good/failed/missing or job/run ID].
Action [what, by whom, expected effect]. Data integrity [verified/under investigation].
Owner [name]. Next update [UTC]. Incident [link]. Recovery decision [owner/time].
```

## 10. Post-Incident Checklist & Maintenance

### Evidence and follow-up

- [ ] Record declaration, detection, alert delivery, acknowledgment, first failed request, mitigation, last failure and verified recovery in UTC.
- [ ] Save sanitized CLI output for before/after Argo status, workload readiness, digest comparison, probes, relevant events, workflow run and recovery status. Include failed and missing samples.
- [ ] For data incidents attach manifest/checksum results, date, row counts, job IDs and SQL reconciliation. Keep raw learner data and private dumps in approved restricted storage.
- [ ] Confirm external reachability, clear alert state, both schedules and next eligible run. Distinguish repair of telemetry from recovery of the underlying backup.
- [ ] Record actual RTO/RPO and residual data loss if applicable. Document any manual steps, release divergence, spent time, owners and due dates in Redmine.
- [ ] Restore normal schedules and access, rotate temporary credentials, close the incident and schedule review for SEV-1/2.
- [ ] Update this runbook after changes to runner identities, release semantics, Grafana collector revisions, holiday dates, Databricks job IDs or recipient.

### Handover review checklist for task 660843

| Reviewer demonstration | Acceptance evidence |
|---|---|
| Find deployment, start/stop and rollback within one minute | Identify correct workflow, current release, target, owner, verification step and previous record. |
| Diagnose one alert | Locate the exact title, pending period, first read-only command, impact and escalation path. |
| Explain and measure service level | Give the allowed window and vantage, calculate good/failed/missing with the correct denominator, attach dated data. |
| Support a failed data day | Trace scheduled export → private S3 → volume → receipt → Bronze/Silver/Gold; demonstrate approved replay/backfill and attach reconciliation. |
| Recover from loss | Identify retained recovery point, verify four hashes, restore into isolated targets and record measured RTO/RPO. |
| Rebuild readiness | Walk §5 from account access to verified release, fresh telemetry and a successful data day. Confirm vault access, contacts, archive ownership and the cutoff for retained records. |
| Sign-off | `[REVIEWER]` · `[DATE]` · `[EVIDENCE_OR_TICKET_URL]` · `[FOLLOW_UP_OWNER_AND_DATE]` |

**Review boundary, 24 Dec 2026.** The source revision, both application clusters, PROD CronJobs, monitoring workloads, publishing receipt and Databricks job configuration were checked. The WBS and Academy documentation guideline supplied the task criteria; the Redmine API required authenticated access. The rebuild, teardown, restore and notification instructions were reviewed without exercising them on the running environments during this documentation review.
