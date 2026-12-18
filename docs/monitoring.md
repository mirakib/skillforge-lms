# LearnHub monitoring

## Components

| Component | Signal |
| --- | --- |
| Grafana Alloy | Scrapes private metrics, runs the internal catalog probe, and sends approved application and PROD backup status fields to Grafana Cloud over HTTPS. |
| Node Exporter | Linux CPU, available memory, and filesystem capacity. DEV represents the WSL Linux node. PROD represents the EC2 node. |
| kube-state-metrics | Kubernetes node readiness and pressure, replica readiness, pod phases, restarts, PVCs, and Kubernetes backup Job states. |
| kubelet cAdvisor | Pod CPU and memory. Alloy verifies the kubelet certificate and uses its Kubernetes service account to authenticate. |
| Grafana Cloud | The side-by-side operator dashboard, alert evaluation, and email delivery. |

Each cluster runs one Alloy replica, one kube-state-metrics replica, and one Node Exporter pod per node. The exporters use private ClusterIP services. Grafana uses `learnhub-dev` and `learnhub-prod` cluster labels, so a change in the EC2 public IP requires no update to the monitoring configuration.

## One-time Grafana setup

1. In the Grafana Cloud Portal, create two tokens scoped to the `goldcobra3340` stack, one for DEV and one for PROD. Give each token `metrics:write` and `logs:write`.
2. In the Grafana stack, create a service account named `learnhub-provisioning` with the Editor role. Create a token for the publisher.
3. In GitHub, open **Settings → Environments → grafana** and add the following settings.

| Setting | Where | Value |
| --- | --- | --- |
| `GRAFANA_SERVICE_ACCOUNT_TOKEN` | Secret | Grafana service account token |
| `GRAFANA_ALERT_EMAIL` | Variable | Approved LearnHub operator email address |
| `GRAFANA_PROD_EXCLUDED_DATES` | Variable | Optional YYYY-MM-DD dates separated by spaces. Copy future holidays from the active PROD EC2 schedule. |

For signed-in users with access to this Grafana stack, the dashboard is at [LearnHub Operator Dashboard](https://goldcobra3340.grafana.net/d/learnhub-operator) after the publishing workflow completes.

## Install DEV, then PROD

| Target | Run on | `TARGET` | `APP_NAMESPACE` |
| --- | --- | --- | --- |
| DEV | Ubuntu WSL with the DEV K3s cluster | `dev` | `learnhub-dev` |
| PROD | PROD EC2 through Session Manager during operating hours | `prod` | `learnhub-prod` |

1. On the target node, open the checkout containing the reviewed monitoring commit. Argo CD needs read access to this commit on GitHub through the existing repository configuration.
2. In Bash, select the target and set the full Git commit SHA. Enter that cluster's Alloy token at the hidden prompt.

```bash
TARGET=dev
APP_NAMESPACE=learnhub-dev
REVISION='<full reviewed Git commit SHA>'

sudo -v
sudo k3s kubectl create namespace monitoring --dry-run=client -o yaml |
  sudo k3s kubectl apply --server-side -f -
read -r -s -p 'Enter the Alloy token for this cluster: ' alloy_token
printf '\n'
if [[ -n "$alloy_token" ]]; then
  printf '%s' "$alloy_token" |
    sudo k3s kubectl -n monitoring create secret generic learnhub-grafana-cloud \
      --from-file=token=/dev/stdin --dry-run=client -o json |
    sudo k3s kubectl apply --server-side -f -
fi
unset alloy_token
```

3. Register the monitoring application with the existing Argo CD instance. On a new cluster, the existing `infra/gitops/bootstrap.sh` also registers it when `LEARNHUB_MONITORING_REVISION` is set and the Alloy Secret already exists.

```bash
sudo k3s kubectl -n monitoring get secret learnhub-grafana-cloud -o name &&
  sed -e "s/__NAMESPACE__/$APP_NAMESPACE/g" -e "s/__VALUES__/$TARGET/g" \
      -e "s/__REVISION__/$REVISION/g" infra/gitops/monitoring.yaml |
  sudo k3s kubectl apply --server-side -f -
```

4. Verify Argo CD sync and the monitoring pods on DEV. After successful DEV verification, repeat the setup on PROD with the same reviewed SHA and the PROD token.

```bash
sudo k3s kubectl -n argocd get application learnhub-monitoring
sudo k3s kubectl -n monitoring get pods,services -o wide
sudo k3s kubectl -n monitoring top pods
sudo k3s kubectl top node
sudo k3s kubectl -n monitoring logs deployment/learnhub-alloy -c alloy --since=10m
```

5. On GitHub, open **Actions → Publish LearnHub Monitoring → Run workflow** on `main`. The workflow finds the stack's managed data sources and publishes the dedicated LearnHub dashboard, contact points, and alert rules.

## Verify data and alerts

| Check | Expected |
| --- | --- |
| Prometheus Explore | `up{job=~"learnhub-.*"}` shows DEV and PROD with healthy scrapes. Compare `learnhub-node-exporter`, `learnhub-kube-state`, `learnhub-cadvisor`, and `learnhub-catalog-probe`. |
| Loki Explore | `{cluster="learnhub-dev",service=~".+"}` returns structured events. Repeat for PROD. API paths, payloads, and arbitrary error text are excluded by the collector. |
| Operator dashboard | Workload readiness, pod phases, node pressure, restarts, CPU, memory, disk and API success are visible for both clusters. Review total node and collector memory on 4 GB PROD. |
| Email | After authorization for a controlled DEV drill, make a test service unready, wait for the alert, restore it, and verify the resolved message. Capture the alert and recovery timestamps. |
| PROD backups | Compare the PROD database backup panel with the local status file. Each run reports `started` and one terminal status, `succeeded` or `failed`, with the same run ID. |

**CPU** alerts above 80% for five minutes. **API success** is the percentage of 2xx and 3xx frontend API responses out of 2xx–5xx responses in the last 15 minutes, including the catalog probe. The alert evaluates after at least five samples. The in-cluster catalog probe tests the frontend-to-catalog path. The [public availability observation](service-level-target-and-signals.md#learner-availability) measures the external PROD path separately.

**PROD alert hours** are weekdays 09:00–17:00 Asia/Dhaka, excluding the holidays entered in GitHub. Grafana suppresses out-of-hours conditions and the dashboard retains the sample history. DEV alerts evaluate continuously. The collector reports missing scrapes separately from service readiness.

## Connect the PROD backup status source

Complete these steps on the PROD EC2 node **before** syncing a monitoring revision that mounts the backup status file.

1. Install `infra/monitoring/backup-events.sh` as `/usr/local/sbin/learnhub-backup-events` with mode `0755`. Create `/var/log/learnhub/backup-status.jsonl` as a root-owned `0644` file if it is missing. Alloy mounts only this file and reads it without write access.
2. In `/etc/cron.d/learnhub-database-backup`, place `/usr/local/sbin/learnhub-backup-events` directly before the existing `timeout` command. Retain the cron time, user, timeout, backup arguments, and output redirections. The current schedule is weekdays at **16:15 Asia/Dhaka**. The wrapper returns the exit code of the original command and records only the run ID, status, exit code, and UTC timestamp.
3. Sync the reviewed PROD monitoring revision, then rerun **Publish LearnHub Monitoring** on `main`. The PROD backup panel and email rules read the same Loki event stream.

```logql
{cluster="learnhub-prod",service="database-backup"} | json | __error__=""
```

Compare Grafana Explore with `sudo tail /var/log/learnhub/backup-status.jsonl` after the next scheduled backup. A failure alert relies on the backup command returning a nonzero status. A lost node ends collection, which is covered separately by the missing-metrics alerts.

## Validate or roll back

```bash
helm dependency build infra/helm/monitoring
helm template learnhub-monitoring infra/helm/monitoring --namespace monitoring \
  -f infra/helm/monitoring/values-dev.yaml
helm template learnhub-monitoring infra/helm/monitoring --namespace monitoring \
  -f infra/helm/monitoring/values-prod.yaml
python3 infra/grafana/publish.py --validate
```

For an Argo rollback, re-register the monitoring application with its previous reviewed Git SHA. For a Grafana rollback, restore the previously reviewed dashboard and rule definitions in Git and rerun the publishing workflow.
