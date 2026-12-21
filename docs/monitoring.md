# LearnHub monitoring runbook

**Version 2.0 · 18 December 2026 · Checkpoint 3 operational update**

| Open | Use it for |
| --- | --- |
| [LearnHub Operator Dashboard](https://goldcobra3340.grafana.net/d/learnhub-operator) | Compare DEV and PROD health, resource use, API results, and logs. |
| [Grafana alert rules](https://goldcobra3340.grafana.net/alerting/list) | Inspect pending, firing, and resolved rules in the `LearnHub Operations` folder. |
| [Publish LearnHub Monitoring](https://github.com/mirakib/skillforge-lms/actions/workflows/publish-monitoring.yml) | Apply the dashboard, contact points, and alert rules from `main`. |
| [Verify coverage](#verify-data-and-alerts) | Check the collectors, examine telemetry, and capture evidence. |
| [Repository file map](#repository-file-map) | Find the configuration to edit. |

## Architecture and data flow

| Setting | DEV | PROD |
| --- | --- | --- |
| Platform | Single-node K3s on Ubuntu WSL | Single-node K3s on a 4 GB AWS EC2 instance |
| Cluster label and application namespace | `learnhub-dev` | `learnhub-prod` |
| Collector namespace | `monitoring` | `monitoring` |
| Argo CD application | `argocd/learnhub-monitoring` | `argocd/learnhub-monitoring` |
| Helm override | `values-dev.yaml` | `values-prod.yaml` |
| Alert window | Continuous | Weekdays 09:00–17:00 Asia/Dhaka, with configured holiday exclusions |

- **Metrics.** Alloy scrapes Node Exporter, kube-state-metrics, the kubelet cAdvisor endpoint, and its own catalog probe. It adds the cluster label and forwards samples to Grafana Cloud over HTTPS.
- **Logs.** Alloy reads allowlisted application container logs through the Kubernetes API. On PROD it also tails a dedicated, read-only file for database backup status events. It sends both streams to Loki over HTTPS.
- **Deployment.** Argo CD renders the monitoring chart from a reviewed Git commit and applies the environment override. GitHub Actions publishes the Grafana resources separately from the cluster rollout.
- **Connectivity.** Node Exporter and kube-state-metrics use private ClusterIP services. Each collector connects outbound to fixed Grafana endpoints. The dashboard identifies PROD by its cluster label, so EC2 public IP changes require no monitoring update.

## Components and data sources

| Component | How it runs | What it collects or controls |
| --- | --- | --- |
| Grafana Alloy | One Deployment replica per cluster with a config reloader | Scrapes metrics, probes the catalog, filters logs, and forwards telemetry. |
| Node Exporter | One DaemonSet pod per Linux node | Linux CPU, memory, filesystem, and boot metrics. DEV represents the WSL Linux node. PROD represents the EC2 node. |
| kube-state-metrics | One Deployment replica per cluster | Kubernetes object state, including readiness, pod phases, restarts, node conditions, PVCs, and Job status. |
| Kubelet cAdvisor | Existing kubelet endpoint on each node | Container CPU and memory under `/metrics/cadvisor`. Alloy verifies the kubelet certificate and authenticates with its service account. |
| Alloy blackbox catalog probe | Component inside Alloy | Requests `/api/courses/catalog` through the cluster’s frontend Service. Expects HTTP `200` and a response body starting with a JSON array. |
| PROD backup status wrapper | Invoked by Linux cron on the EC2 host | Writes the run ID, event time, status, and exit code for the existing backup. Alloy reads the JSON lines from a single mounted file. |
| Argo CD Core | Existing GitOps controller in each cluster | Tracks the pinned monitoring revision and reconciles its resources. |
| Grafana Cloud | Shared stack `goldcobra3340` | Stores telemetry, renders the dashboard, evaluates the rules, and delivers email notifications. |

| Metric job | Interval | Useful signal |
| --- | --- | --- |
| `learnhub-node-exporter` | 60 seconds | `node_cpu_seconds_total`, memory and filesystem metrics |
| `learnhub-kube-state` | 30 seconds | Deployment availability, StatefulSet readiness, pod state, and node conditions |
| `learnhub-cadvisor` | 60 seconds | `container_cpu_usage_seconds_total` and `container_memory_working_set_bytes` |
| `learnhub-catalog-probe` | 60 seconds | `probe_success`, `probe_duration_seconds`, and `probe_http_status_code`. The probe has a five-second HTTP timeout. |

| Data source or input | Name | Usage |
| --- | --- | --- |
| Managed Prometheus-compatible metrics | `grafanacloud-goldcobra3340-prom` | PromQL queries for host, Kubernetes, scrape, and catalog metrics. |
| Managed Loki logs | `grafanacloud-goldcobra3340-logs` | LogQL queries for application events, API response ratios, and PROD backup events. |
| Grafana expressions | Built-in `__expr__` | Applies alert thresholds and the PROD operating-hours gate to query results. |

| Ingestion setting | Metrics | Logs |
| --- | --- | --- |
| Destination | `https://prometheus-prod-43-prod-ap-south-1.grafana.net/api/prom/push` | `https://logs-prod-028.grafana.net/loki/api/v1/push` |
| Instance ID used as the username | `3862809` | `1927072` |
| Password field | Cluster’s Grafana Cloud Access Policy token with `metrics:write` | Same cluster token with `logs:write` |

- Application log sources are the frontend, users, courses, enrollments, and notifications containers. The collector keeps approved event names, HTTP status, and duration fields. Application paths, payloads, and arbitrary error text are filtered out.
- The frontend API stream carries `scope="api"` for the log-based response ratio. Backup events use `service="database-backup"` in PROD.
- If the Grafana stack changes, retrieve the ingestion endpoints and instance IDs from the Cloud Portal and update the chart and publisher. [Grafana Cloud endpoint guide](https://grafana.com/docs/grafana-cloud/platform/security-and-account-management/account-management/cloud-stacks/#find-instance-endpoints)

### Collector resources

| Workload | CPU request | Memory request | Memory limit |
| --- | --- | --- | --- |
| Alloy collector in DEV | `75m` | `128Mi` | `384Mi` |
| Alloy collector in PROD | `50m` | `128Mi` | `256Mi` |
| Node Exporter | `15m` | `24Mi` | `64Mi` |
| kube-state-metrics | `20m` | `32Mi` | `96Mi` |

The Alloy Deployment also runs a config reloader. Use `kubectl top pods` and `kubectl top node` for current usage.

## One-time Grafana setup

| Before you start | Access or component |
| --- | --- |
| Grafana | Sign in to the LearnHub stack with permission to create stack-scoped access policies and service accounts. |
| GitHub | Repository access to configure the `grafana` Actions environment and run workflows on `main`. |
| DEV and PROD | Sudo access to K3s, a running Argo CD Core instance, and a trusted checkout at the reviewed revision. Argo CD needs its existing read access to the private GitHub repository. |
| PROD backups | The existing Linux backup cron and its backup command must be available before connecting the status wrapper. |

### 1. Create the two Alloy ingestion tokens

1. Open **Administration → Users and access → Cloud access policies** in the Grafana stack.
2. Create a stack-scoped access policy for DEV and one for PROD. Select `metrics:write` and `logs:write` for each.
3. Open each policy, choose **Add token**, then generate and copy its token. Keep the DEV and PROD tokens separate. The policy names are administrative labels, for example `allo-dev` and `alloy-prod`.
4. Use each token only in the matching cluster’s Kubernetes Secret. [Grafana access policies and tokens](https://grafana.com/docs/grafana-cloud/platform/security-and-account-management/security-and-access/authentication-and-permissions/access-policies/create-access-policies/)

### 2. Create the Grafana publishing token

1. Open **Administration → Users and access → Service accounts → Add service account**.
2. Create `learnhub-provisioning` with the **Editor** role.
3. Open the service account, select **Add service account token**, generate it, and copy it for GitHub. [Grafana service accounts](https://grafana.com/docs/grafana/latest/administration/service-accounts/)

### 3. Add the GitHub settings

1. Open **Settings → Environments** in the GitHub repository.
2. Open or create the `grafana` environment.
3. Add the secret and variables below. [GitHub environment settings](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

| Name | Type | Value |
| --- | --- | --- |
| `GRAFANA_SERVICE_ACCOUNT_TOKEN` | Environment secret | Grafana service account token from step 2 |
| `GRAFANA_ALERT_EMAIL` | Environment variable | Approved LearnHub operator email address |
| `GRAFANA_PROD_EXCLUDED_DATES` | Optional environment variable | Space-separated `YYYY-MM-DD` dates from the active EC2 holiday schedule, for example `2026-12-25` |

The publishing workflow reads the holiday list when it builds the PROD alert expressions. Run it again whenever the alert recipient or holiday list changes.

## Install DEV, then PROD

### 4. Add the Alloy Secret to each cluster

| Target | Terminal | `TARGET` | `APP_NAMESPACE` |
| --- | --- | --- | --- |
| DEV | Ubuntu WSL | `dev` | `learnhub-dev` |
| PROD | EC2 Session Manager during operating hours | `prod` | `learnhub-prod` |

1. Start in DEV. Open **Bash** first if Session Manager opens `sh` on PROD. Bash handles the hidden token prompt.
2. Run this block, enter the token for the current cluster at the prompt, and confirm the Secret name appears.

```bash
(
  set -euo pipefail
  sudo -v
  sudo k3s kubectl create namespace monitoring --dry-run=client -o yaml |
    sudo k3s kubectl apply --server-side -f -
  read -r -s -p 'Enter the Alloy token for this cluster: ' alloy_token
  printf '\n'
  test -n "$alloy_token"
  printf '%s' "$alloy_token" |
    sudo k3s kubectl -n monitoring create secret generic learnhub-grafana-cloud \
      --from-file=token=/dev/stdin --dry-run=client -o yaml |
    sudo k3s kubectl apply --server-side -f -
)
sudo k3s kubectl -n monitoring get secret learnhub-grafana-cloud -o name
```

### 5. Register the monitoring application

1. For PROD, first prepare the status file as described in [Connect the PROD backup status source](#connect-the-prod-backup-status-source).
2. Run from the reviewed repo checkout. Use the values from the target table and the full approved revision SHA. The example below selects DEV.

```bash
TARGET=dev
APP_NAMESPACE=learnhub-dev
REVISION='<full reviewed Git commit SHA>'

(
  set -euo pipefail
  [[ "$REVISION" =~ ^[0-9a-f]{40}$ ]]
  sudo k3s kubectl -n monitoring get secret learnhub-grafana-cloud -o name
  sed -e "s/__NAMESPACE__/$APP_NAMESPACE/g" \
      -e "s/__VALUES__/$TARGET/g" \
      -e "s/__REVISION__/$REVISION/g" infra/gitops/monitoring.yaml |
    sudo k3s kubectl apply --server-side -f -
)
```

3. Confirm Argo CD reports the expected revision as `Synced` and `Healthy`. Check the pods and verify telemetry using [Verify data and alerts](#verify-data-and-alerts).

```bash
sudo k3s kubectl -n argocd get application learnhub-monitoring \
  -o 'custom-columns=REVISION:.status.sync.revision,SYNC:.status.sync.status,HEALTH:.status.health.status'
sudo k3s kubectl -n monitoring get pods,services -o wide
sudo k3s kubectl -n monitoring top pods
sudo k3s kubectl top node
```

4. After DEV passes, repeat steps 4 and 5 on PROD with the PROD token and overrides.
5. For a fresh Argo CD setup, `infra/gitops/bootstrap.sh` can register monitoring during bootstrap when `LEARNHUB_MONITORING_REVISION` is set to the full reviewed SHA and the Alloy Secret is present.

### 6. Publish the dashboard and alert rules

1. Confirm both clusters have started sending telemetry.
2. Open **Actions → Publish LearnHub Monitoring → Run workflow**. Select `main` and start a new run.
3. Confirm **Validate Dashboard and Alert Definitions** and **Apply Grafana Resources** succeed. The latter logs the rule count and dashboard URL. [Publishing workflow](https://github.com/mirakib/skillforge-lms/actions/workflows/publish-monitoring.yml)
4. Open **Dashboards → LearnHub Operations → LearnHub Operator Dashboard**. In **Alerting → Alert rules**, find **LearnHub Monitoring** in the same folder. [Operator dashboard](https://goldcobra3340.grafana.net/d/learnhub-operator)

## Operator dashboard panels

- Dashboard UID `learnhub-operator`. DEV is on the left and PROD is on the right.
- Default range is the last three hours, with one-minute refresh and Asia/Dhaka display time. Use an explicit range when capturing a drill.
- `Prometheus` and `Loki` below refer to the managed data sources listed above.

| DEV / PROD panel IDs | Panel | Source | What to look for |
| --- | --- | --- | --- |
| 1 / 2 | Workloads ready | Prometheus | Availability for frontend, users, courses, enrollments, notifications, Postgres, MongoDB, and RabbitMQ. `1` means at least one replica is available or ready. `0` means unavailable. A missing workload can have no series. |
| 3 / 4 | Pods by phase | Prometheus | Counts of pods by Kubernetes phase. An increase in `Pending` or `Failed` needs investigation. `Running` is a pod phase, so check readiness in the workload panel. |
| 5 / 6 | Node ready and pressure | Prometheus | `Ready` should be `1`. Memory, disk, and PID pressure conditions should be `0`. |
| 7 / 8 | Node CPU | Prometheus | Five-minute average Linux host CPU usage. The CPU alert threshold is `80%`. |
| 9 / 10 | Node memory and disk used | Prometheus | Memory unavailable and root filesystem used, both as percentages. |
| 11 / 12 | Workload CPU | Prometheus | CPU cores used per application pod from cAdvisor. |
| 13 / 14 | Workload memory | Prometheus | Container memory working set summed by application pod. |
| 15 / 16 | Container restarts | Prometheus | New container restarts per pod over a rolling 30-minute window. |
| 17 / 18 | API success and failure rates | Loki | Frontend API response ratios over 15 minutes. HTTP 2xx and 3xx count as success, and 4xx and 5xx count as failure. An empty panel means no usable response samples. |
| 19 / 20 | Catalog probe | Prometheus | Percentage of successful in-cluster catalog probes over 15 minutes. During a frontend outage, the probe can fail while Courses stays ready. |
| 21 / 22 | Collector scrape status | Prometheus | `1` means the target was scraped successfully, `0` means its scrape failed, and missing data means Grafana has no current sample for the target. |
| 23 / 24 | DEV Backup job status / PROD Database backup events | DEV Prometheus / PROD Loki | DEV shows matching Kubernetes backup Jobs when present. PROD shows timestamped `started`, `succeeded`, and `failed` events from the Linux cron. |
| 25 / 26 | Structured application logs | Loki | Filtered events for the five application workloads. PROD backup status has its own panel. |

The internal catalog probe and the frontend traffic ratio describe different signals. Use the [public availability observation](service-level-target-and-signals.md#learner-availability) for the external PROD service-level measurement.

## Alert rule reference

- **31 Grafana-managed rules** in `LearnHub Operations → LearnHub Monitoring`. DEV has 14 and PROD has 17.
- **Pending period** is how long the firing condition must remain true after Grafana first sees it. Check the group’s evaluation interval in Grafana for the live evaluation cadence. Allow for the scrape interval, evaluation interval, and notification timers when checking delivery. [Grafana rule evaluation](https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/)
- All rules use `No data = OK` and `Execution error = Keep last state`. The missing-exporter, missing-state-metrics, and catalog rules explicitly convert a missing series to a failing value. When kube-state-metrics is unavailable, its dedicated alert covers the loss of the workload signal.
- DEV alert conditions are evaluated continuously. For PROD, Grafana combines each rule with an operating-hours check in Prometheus. Rules can fire Monday to Friday from `09:00` inclusive to `17:00` exclusive in Asia/Dhaka, excluding the dates published from `GRAFANA_PROD_EXCLUDED_DATES`. An active incident can clear when the window closes, so confirm recovery against the underlying signal.

| Notification setting | Configured behavior |
| --- | --- |
| Operator email | `LearnHub Operator Email` receives firing and resolved notifications for workload, node, collector, catalog, and API alerts. |
| Backup email | `LearnHub Backup Email` receives the three configured backup statuses. Backup events expire from the alert condition without a resolved email. |
| Recipient | Both contact points use `GRAFANA_ALERT_EMAIL`. |
| Grouping | `alertname`, `cluster`, and `job_name` where present. A backup run keeps one run ID across its start and outcome. |
| First notification | `15s` group wait after a new alert group starts firing. |
| Changes to a group | `5m` group interval. A resolved email can follow the dashboard’s return to Normal by several minutes. |
| Repeated notification | `8h` repeat interval for an unchanged firing group. [Grafana notification timing](https://grafana.com/docs/grafana/latest/alerting/fundamentals/notifications/group-alert-notifications/) |

### Workload readiness rules

- Route for every entry below is **LearnHub Operator Email**.
- **Fires** when the named workload has fewer than one available or ready replica while kube-state-metrics is reachable. A missing workload metric counts as zero when the exporter is reachable.
- **Recovers** when the named workload reports at least one available or ready replica. Verify exporter health and the replica count if the rule clears during a telemetry gap.

| Environment | Exact alert title | Rule UID | Prometheus signal | Pending |
| --- | --- | --- | --- | --- |
| DEV | DEV frontend unavailable | `learnhub-dev-frontend` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| DEV | DEV users unavailable | `learnhub-dev-users` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| DEV | DEV courses unavailable | `learnhub-dev-courses` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| DEV | DEV enrollments unavailable | `learnhub-dev-enrollments` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| DEV | DEV notifications unavailable | `learnhub-dev-notifications` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| DEV | DEV postgres unavailable | `learnhub-dev-postgres` | StatefulSet · `kube_statefulset_status_replicas_ready` | 3m |
| DEV | DEV mongodb unavailable | `learnhub-dev-mongodb` | StatefulSet · `kube_statefulset_status_replicas_ready` | 3m |
| DEV | DEV rabbitmq unavailable | `learnhub-dev-rabbitmq` | StatefulSet · `kube_statefulset_status_replicas_ready` | 3m |
| PROD | PROD frontend unavailable | `learnhub-prod-frontend` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| PROD | PROD users unavailable | `learnhub-prod-users` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| PROD | PROD courses unavailable | `learnhub-prod-courses` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| PROD | PROD enrollments unavailable | `learnhub-prod-enrollments` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| PROD | PROD notifications unavailable | `learnhub-prod-notifications` | Deployment · `kube_deployment_status_replicas_available` | 3m |
| PROD | PROD postgres unavailable | `learnhub-prod-postgres` | StatefulSet · `kube_statefulset_status_replicas_ready` | 3m |
| PROD | PROD mongodb unavailable | `learnhub-prod-mongodb` | StatefulSet · `kube_statefulset_status_replicas_ready` | 3m |
| PROD | PROD rabbitmq unavailable | `learnhub-prod-rabbitmq` | StatefulSet · `kube_statefulset_status_replicas_ready` | 3m |

### Node, collector, catalog, and API rules

Route for every entry below is **LearnHub Operator Email**.

| Environment | Exact alert title | Rule UID | Signal | Fires when | Pending | Healthy condition |
| --- | --- | --- | --- | --- | --- | --- |
| DEV | DEV Node CPU above 80% | `learnhub-dev-high-cpu` | Prometheus · `node_cpu_seconds_total` | Five-minute average host CPU usage > 80%. | 5m | Usage is ≤ 80%. |
| DEV | DEV Node Exporter metrics missing | `learnhub-dev-exporter-missing` | Prometheus · `up`, job `learnhub-node-exporter` | No successful Node Exporter scrape, including a missing series. | 4m | A scrape reports `up=1`. |
| DEV | DEV Kubernetes state metrics missing | `learnhub-dev-state-metrics-missing` | Prometheus · `up`, job `learnhub-kube-state` | No successful kube-state-metrics scrape, including a missing series. | 4m | A scrape reports `up=1`. |
| DEV | DEV Kubernetes node is not ready | `learnhub-dev-node-not-ready` | Prometheus · `kube_node_status_condition` | Node `Ready` is false or missing while kube-state-metrics is reachable. | 2m | Node reports `Ready=true` with kube-state-metrics reachable. |
| DEV | DEV Catalog probe failed | `learnhub-dev-catalog-probe` | Prometheus · `probe_success` | The in-cluster catalog probe reports failure or its current series is missing. | 2m | Catalog probe reports `probe_success=1`. |
| DEV | DEV API success below 99% | `learnhub-dev-api-success-rate` | Loki · frontend `scope=api` events | 2xx and 3xx share is below 99% among at least five 2xx–5xx responses in 15 minutes. | 2m | Success returns to ≥ 99% with enough samples. |
| PROD | PROD Node CPU above 80% | `learnhub-prod-high-cpu` | Prometheus · `node_cpu_seconds_total` | Five-minute average host CPU usage > 80%. | 5m | Usage is ≤ 80%. |
| PROD | PROD Node Exporter metrics missing | `learnhub-prod-exporter-missing` | Prometheus · `up`, job `learnhub-node-exporter` | No successful Node Exporter scrape, including a missing series. | 4m | A scrape reports `up=1`. |
| PROD | PROD Kubernetes state metrics missing | `learnhub-prod-state-metrics-missing` | Prometheus · `up`, job `learnhub-kube-state` | No successful kube-state-metrics scrape, including a missing series. | 4m | A scrape reports `up=1`. |
| PROD | PROD Kubernetes node is not ready | `learnhub-prod-node-not-ready` | Prometheus · `kube_node_status_condition` | Node `Ready` is false or missing while kube-state-metrics is reachable. | 2m | Node reports `Ready=true` with kube-state-metrics reachable. |
| PROD | PROD Catalog probe failed | `learnhub-prod-catalog-probe` | Prometheus · `probe_success` | The in-cluster catalog probe reports failure or its current series is missing. | 2m | Catalog probe reports `probe_success=1`. |
| PROD | PROD API success below 99% | `learnhub-prod-api-success-rate` | Loki · frontend `scope=api` events | 2xx and 3xx share is below 99% among at least five 2xx–5xx responses in 15 minutes. | 2m | Success returns to ≥ 99% with enough samples. |

- The CPU rule uses a five-minute average **and** requires that the resulting value stay above 80% for its separate five-minute pending period.
- The API denominator includes frontend catalog probe traffic. Below five usable responses in 15 minutes the rule has no qualifying sample. The dashboard can still display the observed ratio.
- The catalog probe exercises the frontend-to-Courses route. A catalog alert can accompany a frontend outage even when the Courses pod is ready.

### PROD backup event rules

- Route is **LearnHub Backup Email**. The source is Loki with `cluster="learnhub-prod"` and `service="database-backup"`.
- Each rule checks for a matching event by `job_name` in the last five minutes during the PROD alert window. `0s` means the rule can fire on the next evaluation that sees the event.
- A rule clears when the matching event ages out of the query window. Success and failure are separate notifications with the same run ID as the start event.

| Environment | Exact alert title | Rule UID | Loki event | Fires when | Pending |
| --- | --- | --- | --- | --- | --- |
| PROD | PROD Database backup started | `learnhub-prod-backup-started` | `status=started` | The cron wrapper recorded that it was about to run the backup command. | 0s |
| PROD | PROD Database backup failed | `learnhub-prod-backup-failed` | `status=failed` | The backup command returned a nonzero exit code, including a timeout. | 0s |
| PROD | PROD Database backup completed | `learnhub-prod-backup-succeeded` | `status=succeeded` | The backup command returned exit code zero. | 0s |

## Verify data and alerts

### Check cluster and cloud signals

| Check | What to confirm |
| --- | --- |
| Argo CD | `learnhub-monitoring` is `Synced` and `Healthy` at the reviewed revision. |
| Kubernetes | Alloy is `2/2` ready with its config reloader. Node Exporter and kube-state-metrics are `1/1` ready on each single-node cluster. |
| Prometheus Explore | The four LearnHub scrape jobs return `up=1` for each cluster during its monitoring window. |
| Loki Explore | Both clusters return timestamped structured application events. |
| Dashboard | The eight expected workloads appear in each readiness view. PROD stays within the 4 GB instance’s resource capacity. |
| Alerts | The alert group has 32 rules and uses the two expected email contact points. Check rule state and notification history separately when validating delivery. |
| PROD backup | Compare the matching run ID and UTC timestamps in the status file and Loki after a scheduled backup. |

**Prometheus Explore**

```promql
up{cluster=~"learnhub-(dev|prod)",job=~"learnhub-(node-exporter|kube-state|cadvisor|catalog-probe)"}
```

```promql
probe_success{cluster=~"learnhub-(dev|prod)",job="learnhub-catalog-probe"}
```

**Loki Explore**

```logql
{cluster="learnhub-dev",service=~"frontend|users|courses|enrollments|notifications"} | json | __error__=""
```

```logql
{cluster="learnhub-prod",service=~"frontend|users|courses|enrollments|notifications"} | json | __error__=""
```

### Exercise DEV frontend failure and recovery

1. Open the [DEV frontend unavailable rule](https://goldcobra3340.grafana.net/alerting/grafana/learnhub-dev-frontend/view), the operator dashboard, and the recipient inbox.
2. Run the following only from the DEV WSL Bash terminal while no other DEV deployment is in progress. It checks that the frontend is ready, pauses the DEV ApplicationSet’s auto-sync, scales the frontend to zero, and saves UTC-stamped evidence.
3. After the **frontend** firing email arrives, press **Enter** to restore. The script also restores after seven minutes or when interrupted with `Ctrl-C`. The catalog probe email can arrive separately. [ApplicationSet auto-sync behavior](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/#temporarily-toggling-auto-sync-for-applications-managed-by-applicationsets)

```bash
bash <<'BASH'
set -euo pipefail
sudo -v
k=(sudo k3s kubectl)
ns=learnhub-dev
appset="applicationset.argoproj.io/$ns"
app="application.argoproj.io/$ns"
out="$HOME/660806-dev-frontend-$(date -u +%Y%m%dT%H%M%SZ)"

"${k[@]}" get node learnhub-dev -o name
replicas=$("${k[@]}" -n "$ns" get deploy frontend -o jsonpath='{.spec.replicas}')
available=$("${k[@]}" -n "$ns" get deploy frontend -o jsonpath='{.status.availableReplicas}')
[[ "$replicas" -ge 1 && "$replicas" == "$available" ]] ||
  { echo 'Start with all DEV frontend replicas available.'; exit 1; }

original=$("${k[@]}" -n argocd get "$appset" \
  -o jsonpath='{.spec.template.spec.syncPolicy.automated.enabled}')
mkdir -p "$out"
printf 'Evidence directory %s\n' "$out"

set_autosync() {
  "${k[@]}" -n argocd patch "$appset" --type merge \
    -p "{\"spec\":{\"template\":{\"spec\":{\"syncPolicy\":{\"automated\":{\"enabled\":$1}}}}}}"
}

snapshot() {
  date -u +%FT%TZ
  "${k[@]}" -n "$ns" get deploy frontend
  "${k[@]}" -n "$ns" get pods -l app.kubernetes.io/component=frontend -o wide
  "${k[@]}" -n "$ns" get endpointslices -l kubernetes.io/service-name=frontend
}

restore() {
  set +e
  date -u +%FT%TZ
  "${k[@]}" -n "$ns" scale deployment/frontend --replicas="$replicas"
  set_autosync "${original:-null}"
  "${k[@]}" -n "$ns" rollout status deployment/frontend --timeout=120s
  snapshot
}

snapshot 2>&1 | tee "$out/01-before.txt"
trap 'restore 2>&1 | tee "$out/03-recovery.txt"' EXIT
trap 'exit 130' INT TERM HUP

{
  date -u +%FT%TZ
  set_autosync false
  "${k[@]}" -n argocd wait "$app" \
    --for=jsonpath='{.spec.syncPolicy.automated.enabled}'=false --timeout=60s
  "${k[@]}" -n "$ns" scale deployment/frontend --replicas=0
  for attempt in {1..15}; do
    available=$("${k[@]}" -n "$ns" get deploy frontend -o jsonpath='{.status.availableReplicas}')
    [[ "${available:-0}" == 0 ]] && break
    sleep 2
  done
  [[ "${available:-0}" == 0 ]]
  snapshot
} 2>&1 | tee "$out/02-failure.txt"

read -r -t 420 -p 'Press Enter to restore DEV after the frontend firing email arrives: ' \
  </dev/tty || true
BASH
```

4. Verify the original replica count and a successful rollout in `03-recovery.txt`. Take a recovery screenshot showing the DEV frontend healthy and the relevant time range.
5. Save the firing and resolved emails with delivery timestamps. If a message is missing after the rule fires or resolves, check the contact point and notification history. [Grafana notification history](https://grafana.com/docs/grafana-cloud/observe-and-act/alert-and-measure-reliability/alerting/monitor-status/view-notification-history/)

## Connect the PROD backup status source

| Item | Current configuration |
| --- | --- |
| Schedule | `15 10 * * 1-5` in UTC, equivalent to weekdays at **16:15 Asia/Dhaka**, with configured holiday exclusions. |
| Host cron | `/etc/cron.d/learnhub-database-backup`, running as root. |
| Existing timeout | 35 minutes. |
| Installed wrapper | `/usr/local/sbin/learnhub-backup-events` |
| Mounted status file | `/var/log/learnhub/backup-status.jsonl`, root-owned with mode `0644`. Alloy mounts the file read-only. |
| Event fields | `job_name`, `status`, `exit_code`, `timestamp`. The original command’s status is preserved as the wrapper’s exit code. |

1. On PROD, install the reviewed wrapper and prepare its status file **before** Argo CD applies a revision that mounts the file.

```bash
sudo install -m 0755 infra/monitoring/backup-events.sh /usr/local/sbin/learnhub-backup-events
if ! sudo test -d /var/log/learnhub; then
  sudo install -d -m 0755 /var/log/learnhub
fi
if ! sudo test -e /var/log/learnhub/backup-status.jsonl; then
  sudo install -m 0644 /dev/null /var/log/learnhub/backup-status.jsonl
fi
sudo stat -c '%U %a %n' /var/log/learnhub/backup-status.jsonl
```

2. Sync the reviewed PROD monitoring revision. Confirm `learnhub-alloy` becomes ready.
3. In the existing cron entry, insert `/usr/local/sbin/learnhub-backup-events` directly before `/usr/bin/timeout`. Preserve the schedule, user, timeout, backup arguments, and redirections. Check that cron is active after saving.

```bash
sudoedit /etc/cron.d/learnhub-database-backup
sudo grep -q '/usr/local/sbin/learnhub-backup-events' /etc/cron.d/learnhub-database-backup
systemctl is-active cron
```

4. Publish the Grafana configuration from `main`. After a scheduled backup, match the `job_name` and timestamps across the status file, Loki, and the email.

```bash
sudo tail /var/log/learnhub/backup-status.jsonl
```

```logql
{cluster="learnhub-prod",service="database-backup"} | json | __error__=""
```

- Alloy uses the embedded timestamp and discards file events older than 20 minutes before sending. Each backup rule uses a five-minute window. Grafana’s storage retention is configured separately.
- A completed backup run produces `started` and one of `succeeded` or `failed`. A timeout produces a nonzero exit code. If the entire node stops reporting, the collector availability rules cover that signal.
- Match the successful run to the dated private S3 manifest and its three PostgreSQL dumps and MongoDB archive. The 17 December invocation verified upload. Use the isolated restore drill to verify usability and measure recovery. [Backup evidence task #660834](https://redmine.bjitgroup.com/issues/660834) · [Backup decision](adr/0011-prod-backup-schedule-and-status.md)

PROD Alloy also accepts structured events from the Kubernetes backup and enrollment export jobs. The existing backup rules cover the backup's start and terminal events. **PROD Enrollment export failed** routes an export failure event to the operator email during the PROD alert window. Use Kubernetes Job status and events to diagnose failures that happen before a pod can log, including an image pull error. [Data jobs runbook](data-jobs.md)

## Validate or roll back

### Validate locally

Run from a workstation with Helm and a Python environment containing PyYAML.

```bash
helm dependency build infra/helm/monitoring
helm template learnhub-monitoring infra/helm/monitoring --namespace monitoring \
  -f infra/helm/monitoring/values-dev.yaml
helm template learnhub-monitoring infra/helm/monitoring --namespace monitoring \
  -f infra/helm/monitoring/values-prod.yaml
python3 infra/grafana/publish.py --validate
```

### Common operational checks

| Symptom | Check |
| --- | --- |
| A cluster is missing from Explore | Check Argo revision and pod readiness. Check the Secret name in `monitoring` and Alloy’s latest logs for remote-write or Loki authentication errors. Confirm the supplied token matches the cluster and has both write scopes. |
| Node Exporter fails at startup on DEV | Confirm the reviewed DEV override sets `hostRootFsMount.mountPropagation: None` for the private WSL root mount. |
| PROD kube-state-metrics cannot pull an image | Confirm PROD uses the pinned upstream Kubernetes Artifact Registry image from `values-prod.yaml`. |
| DEV catalog probe fails | Check frontend and courses readiness and the frontend Service endpoints. If frontend is down, the internal catalog path can fail before the Courses pod itself shows any issue. |
| A rule shows Normal during a suspected outage | Check the pending period, data source, live group interval, and the PROD operating-hours gate. Verify kube-state-metrics reachability for workload and node readiness rules. |
| Firing is visible but the email is delayed | Compare the configured contact point, the delivery attempt in Grafana, and the notification group wait or group interval. |
| PROD backup panel is empty | Check the last cron time, the wrapper prefix, the latest status line, the read-only Alloy file mount, and the time range in Grafana. |

```bash
sudo k3s kubectl -n monitoring get secret learnhub-grafana-cloud -o name
sudo k3s kubectl -n monitoring logs deployment/learnhub-alloy -c alloy --since=10m
sudo k3s kubectl -n learnhub-dev get deployment frontend courses
```

| Operation | Steps |
| --- | --- |
| Rotate an Alloy token | Create a replacement for the same environment, update its Kubernetes Secret with the hidden prompt, restart Alloy so the pod reloads the token from its environment, then verify ingestion before revoking the old token. |
| Rotate the publishing token | Replace `GRAFANA_SERVICE_ACCOUNT_TOKEN` in the GitHub `grafana` environment and verify a new publish succeeds before revoking the old token. |
| Roll back cluster monitoring | Apply the previous reviewed SHA using the same environment values in [Register the monitoring application](#5-register-the-monitoring-application), then confirm Argo health and ingestion. |
| Roll back Grafana configuration | Restore the previous dashboard and rule definitions on `main`, then run **Publish LearnHub Monitoring** again. The publisher updates resources by their existing UIDs. |

### Task evidence and retention

| Task | Capture |
| --- | --- |
| [#660805](https://redmine.bjitgroup.com/issues/660805) | Operator dashboard with timestamped readiness for both clusters, a structured log example, and retention configuration evidence. |
| [#660806](https://redmine.bjitgroup.com/issues/660806) | Frontend baseline, failure, and recovery output, firing email and timestamp, and dashboard recovery screenshot. Include the resolved email if delivered. |
| [#660808](https://redmine.bjitgroup.com/issues/660808) | Measurement output for the approved external availability window, target, source, and missing samples. |

- The 99% API rule uses frontend access logs over its configured rolling window. The external PROD SLI measures a specific catalog request at public ingress across 480 scheduled slots. Use the probe CSV for the SLI report. [SLI procedure](service-level-target-and-signals.md#learner-availability)
- The WBS specifies seven-day log retention. Grafana Cloud Free documents a 14-day default minimum. Record the effective stack setting or the reviewer’s approved exception before marking the seven-day requirement verified. [WBS evidence requirements](02-wbs.md#w3-s2-t2--publish-health-checks-structured-logs-and-an-operator-dashboard) · [Grafana Cloud log retention](https://grafana.com/docs/grafana-cloud/platform/pricing-and-usage/logs/#retention)

## Repository file map

| File | What it controls |
| --- | --- |
| [Chart.yaml](../infra/helm/monitoring/Chart.yaml) | Monitoring chart and dependency versions for Alloy, Node Exporter, and kube-state-metrics. |
| [Chart.lock](../infra/helm/monitoring/Chart.lock) | Resolved dependency versions. Use it when rebuilding the monitoring chart. |
| [Shared Helm values](../infra/helm/monitoring/values.yaml) | Alloy pipeline and scrape intervals, cloud destinations, log filtering, RBAC, the catalog probe’s NetworkPolicy, and the shared exporter settings. |
| [DEV Helm values](../infra/helm/monitoring/values-dev.yaml) | DEV cluster label, Alloy requests and limit, and WSL-compatible Node Exporter mount settings. |
| [PROD Helm values](../infra/helm/monitoring/values-prod.yaml) | PROD cluster label and Alloy sizing, read-only backup status input, and digest-pinned kube-state-metrics image source. |
| [Argo monitoring manifest](../infra/gitops/monitoring.yaml) | Monitoring AppProject and Application template, allowed sources and destinations, reviewed Git revision, environment values, and auto-sync settings. |
| [Argo bootstrap script](../infra/gitops/bootstrap.sh) | Existing Argo CD bootstrap and optional registration of the monitoring application. |
| [Argo Core settings](../infra/gitops/core/kustomization.yaml) | Argo CD Core release and controller and repo-server resource settings. |
| [Alert definitions](../infra/grafana/alerts.yaml) | Workload inventory and alert signals, thresholds, pending periods, and backup events. |
| [Dashboard JSON](../infra/grafana/dashboard.json) | Panels, layout, data-source types, queries, units, and default time range. |
| [Grafana publisher](../infra/grafana/publish.py) | Maps managed data sources, expands the workload rules, adds PROD operating windows, configures contact points and notification timing, and publishes through the Grafana API. |
| [Publishing workflow](../.github/workflows/publish-monitoring.yml) | Manually validates and publishes Grafana resources from `main` using GitHub settings. |
| [Backup event wrapper](../infra/monitoring/backup-events.sh) | Emits structured start and terminal status around the existing backup command while preserving its exit code. |
| [PROD EC2 schedule](../infra/terraform/environments/prod/schedules.tf) | Start and stop schedule and holiday exclusion logic. Match Grafana’s configured PROD holidays to the active schedule. |
