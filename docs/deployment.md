# LearnHub Helm deployment on K3s

Run the commands from the repository root in **WSL Bash**. Start at [Prerequisites](#4-prerequisites) for a fresh cluster. Use [Adopt an existing DEV deployment](#adopt-an-existing-dev-deployment) for a namespace previously deployed with the raw manifests.

## 1. Cluster overview

The cluster details below were verified on 8 December 2026.

| Setting | Value |
| --- | --- |
| Host | Ubuntu 26.04.1 LTS on WSL2, `amd64` |
| K3s node | `learnhub-dev`, single control-plane node |
| K3s version | `v1.37.3+k3s1` |
| Container runtime | containerd `2.3.7-k3s1` |
| Admin kubeconfig | `/etc/rancher/k3s/k3s.yaml`, used by `sudo k3s kubectl` |
| Application namespace | `learnhub-dev` |
| Helm chart | [`infra/helm/learnhub`](../infra/helm/learnhub/Chart.yaml) |
| DEV release and values | `learnhub` · [`values-dev.yaml`](../infra/helm/learnhub/values-dev.yaml) |
| PROD namespace and values | `learnhub-prod` · [`values-prod.yaml`](../infra/helm/learnhub/values-prod.yaml) |
| Storage | `local-path` via `rancher.io/local-path`, with `WaitForFirstConsumer` |
| Frontend access | [http://127.0.0.1:18080](http://127.0.0.1:18080) through a port-forward to Service `frontend:8080` |

### Check the K3s node and its readiness

```sh
sudo k3s kubectl get nodes -o wide
```

### Confirm the LearnHub namespace exists

```sh
sudo k3s kubectl get namespace learnhub-dev
```

### Check the local persistent storage class

```sh
sudo k3s kubectl get storageclass local-path
```

## 2. Service overview

All eight workloads use one replica. Kubernetes uses the local image cache in DEV through `imagePullPolicy: Never`. The Deployments use a rolling update with zero surge and one unavailable replica allowed, so an update can briefly interrupt that service. The [workload inventory](#3-kubernetes-object-inventory) lists the CPU and memory limits.

### Frontend

**Deployment `frontend` · 1 replica · HTTP `8080` via Service `frontend`.** Nginx serves the React UI and routes `/api/*` to the four APIs over cluster DNS. The `learnhub-nginx` ConfigMap supplies the routes. Startup, liveness, and readiness all check `/health/live`. Reach the frontend from the host through the localhost port-forward in section 5.

### Users

**Deployment `users` · 1 replica · HTTP `8000` via Service `users`.** Creates accounts, signs users in, and serves profiles. Its init container waits for the PostgreSQL database `users_db`, using `learnhub-users-db`. The `learnhub-auth` Secret supplies the JWT signing key. Liveness checks `/health/live` and readiness checks PostgreSQL through `/health/ready`.

### Courses

**Deployment `courses` · 1 replica · HTTP `8000` via Service `courses`.** Serves the course catalog and handles lesson authoring and publishing. Its init container waits for `courses_db` using `learnhub-courses-db`. Liveness checks `/health/live` and readiness checks PostgreSQL through `/health/ready`.

### Enrollments

**Deployment `enrollments` · 1 replica · HTTP `8000` via Service `enrollments`.** Stores enrollments, lesson progress, and pending events in `enrollment_db`. Calls Users and Courses at `http://users:8000` and `http://courses:8000` and publishes events to RabbitMQ on `5672`. Liveness checks `/health/live`. Readiness checks PostgreSQL and the Users and Courses APIs through `/health/ready`.

### Notifications

**Deployment `notifications` · 1 replica · HTTP `8000` via Service `notifications`.** Consumes RabbitMQ events and stores inbox entries in MongoDB's `notifications_db`. Uses the `learnhub-notifications-db` and `learnhub-broker` Secrets. Liveness checks `/health/live`. Readiness requires a MongoDB response and an active RabbitMQ consumer. The Node.js old-space heap limit is 112 MiB.

### PostgreSQL

**StatefulSet `postgres` · 1 replica · TCP `5432` via Service `postgres`.** The bootstrap Job creates `users_db`, `courses_db`, and `enrollment_db` with separate database roles. The `learnhub-postgres-access` ConfigMap requires SCRAM authentication. The server uses `shared_buffers=64MB` and `max_connections=40`, and stores data on the 5 GiB `data-postgres-0` PVC. Startup and readiness use `pg_isready`. Liveness checks TCP `5432`.

### MongoDB

**StatefulSet `mongodb` · 1 replica · TCP `27017` via Service `mongodb`.** Its init container provisions the Notifications database and user. MongoDB runs with authentication enabled and a WiredTiger cache setting of `0.256` GB. Data is stored on the 3 GiB `data-mongodb-0` PVC. Startup and liveness check TCP `27017`. Readiness uses an authenticated `mongosh` ping.

### RabbitMQ

**StatefulSet `rabbitmq` · 1 replica · AMQP `5672` via Service `rabbitmq`.** Enrollments publishes events and Notifications consumes them. The broker uses the stable node name `rabbit@rabbitmq-0`, an absolute memory watermark of 256 MiB, and the 2 GiB `data-rabbitmq-0` PVC. Startup, liveness, and readiness check TCP `5672`.

## 3. Kubernetes object inventory

The replica counts describe the desired state of the DEV Helm release. Provision the namespace, Secrets, and PROD storage class separately from the release.

### Namespace and workloads

CPU and memory limits below apply to the main container. The eight long-running workloads have a combined memory limit of 2336 MiB. The [resource budget](../infra/helm/learnhub/values.yaml) also sets requests and init-container limits.

| No. | Kind | Name | Replicas or runs | Port | CPU / memory limit | Purpose |
| ---: | --- | --- | --- | ---: | --- | --- |
| 1 | Namespace | `learnhub-dev` | — | — | — | Scope for all LearnHub DEV resources |
| 2 | Deployment | `frontend` | 1 | 8080 | 75m / 64Mi | Serves the React app and proxies APIs through Nginx |
| 3 | Deployment | `users` | 1 | 8000 | 150m / 160Mi | Accounts, sign-in, and profiles |
| 4 | Deployment | `courses` | 1 | 8000 | 150m / 160Mi | Catalog, course authoring, and publishing |
| 5 | Deployment | `enrollments` | 1 | 8000 | 200m / 224Mi | Enrollment, progress, and the RabbitMQ event publisher |
| 6 | Deployment | `notifications` | 1 | 8000 | 175m / 192Mi | RabbitMQ consumer and student inbox API |
| 7 | StatefulSet | `postgres` | 1 | 5432 | 300m / 448Mi | PostgreSQL server for Users, Courses, and Enrollments |
| 8 | StatefulSet | `mongodb` | 1 | 27017 | 350m / 640Mi | Notifications database |
| 9 | StatefulSet | `rabbitmq` | 1 | 5672 | 250m / 448Mi | AMQP event broker |
| 10 | Job | `postgres-bootstrap-v1` | 1 completion | — | 100m / 128Mi | Creates PostgreSQL databases and service roles. Deadline 600 seconds |

The frontend probes `/health/live`. The four APIs use `/health/live` for liveness and `/health/ready` for readiness.

### Services

Each Service uses TCP. Browser traffic enters through the frontend port-forward.

| No. | Service | Addressing | Port | Target |
| ---: | --- | --- | ---: | --- |
| 11 | `frontend` | ClusterIP | 8080 | Nginx frontend |
| 12 | `users` | ClusterIP | 8000 | Users API |
| 13 | `courses` | ClusterIP | 8000 | Courses API |
| 14 | `enrollments` | ClusterIP | 8000 | Enrollments API |
| 15 | `notifications` | ClusterIP | 8000 | Notifications API |
| 16 | `postgres` | ClusterIP | 5432 | PostgreSQL client connections |
| 17 | `postgres-headless` | Headless | 5432 | PostgreSQL pod identity |
| 18 | `mongodb` | ClusterIP | 27017 | MongoDB client connections |
| 19 | `mongodb-headless` | Headless | 27017 | MongoDB pod identity |
| 20 | `rabbitmq` | ClusterIP | 5672 | AMQP client connections |
| 21 | `rabbitmq-headless` | Headless | 5672 | RabbitMQ pod identity |

### Persistent volume claims

All three claims use `local-path` and `ReadWriteOnce`. The StatefulSets retain their claims when scaled down or deleted. The storage class has a `Delete` reclaim policy, so deleting a claim can delete its backing data.

| No. | PVC | Capacity | Data |
| ---: | --- | ---: | --- |
| 22 | `data-postgres-0` | 5Gi | Users, courses, enrollments, and the outbox |
| 23 | `data-mongodb-0` | 3Gi | Notification inbox |
| 24 | `data-rabbitmq-0` | 2Gi | Broker state and queued messages |

### ConfigMaps

| No. | ConfigMap | Purpose |
| ---: | --- | --- |
| 25 | `learnhub-settings` | ConfigMap rendered from the chart's non-secret `settings` values |
| 26 | `learnhub-nginx` | Nginx configuration and service DNS routing |
| 27 | `learnhub-postgres-access` | PostgreSQL client authentication rules |
| 28 | `learnhub-postgres-bootstrap` | SQL for creating databases and roles |
| 29 | `learnhub-postgres-wait` | Database connection check for the Python API init containers |
| 30 | `learnhub-mongo-bootstrap` | MongoDB user and database initialization scripts |
| 31 | `learnhub-rabbitmq` | RabbitMQ configuration and memory threshold |

### NetworkPolicies

| No. | NetworkPolicy | Traffic |
| ---: | --- | --- |
| 32 | `default-deny` | Default deny for pod ingress and egress |
| 33 | `allow-cluster-dns` | LearnHub pods to CoreDNS, UDP and TCP 53 |
| 34 | `frontend` | Namespace pods to frontend 8080, and frontend to API pods on 8000 |
| 35 | `api-from-frontend` | API ingress from frontend on TCP 8000 |
| 36 | `enrollment-api-lookups` | Users and Courses ingress from Enrollments on TCP 8000 |
| 37 | `enrollments` | Enrollments egress to Users and Courses on 8000 and RabbitMQ on 5672 |
| 38 | `notifications` | Notifications egress to MongoDB on 27017 and RabbitMQ on 5672 |
| 39 | `postgres-clients` | Users, Courses, Enrollments, and bootstrap Job egress to PostgreSQL on 5432 |
| 40 | `postgres` | PostgreSQL ingress on TCP 5432 from the three APIs and bootstrap Job |
| 41 | `mongodb` | MongoDB ingress from Notifications on TCP 27017 |
| 42 | `rabbitmq` | RabbitMQ ingress from Enrollments and Notifications on TCP 5672 |

### Secrets

Provision these Secrets in `learnhub-dev`. The table shows names and keys for mapping credentials from the local, Git-ignored `.env`.

| No. | Secret | Key | Local variable |
| ---: | --- | --- | --- |
| 43 | `learnhub-auth` | `jwt-secret` | `JWT_SECRET` |
| 44 | `learnhub-postgres-admin` | `password` | `POSTGRES_ADMIN_PASSWORD` |
| 45 | `learnhub-users-db` | `password` | `USERS_DB_PASSWORD` |
| 46 | `learnhub-courses-db` | `password` | `COURSES_DB_PASSWORD` |
| 47 | `learnhub-enrollments-db` | `password` | `ENROLLMENTS_DB_PASSWORD` |
| 48 | `learnhub-mongo-admin` | `password` | `MONGO_ADMIN_PASSWORD` |
| 49 | `learnhub-notifications-db` | `password` | `NOTIFICATIONS_DB_PASSWORD` |
| 50 | `learnhub-broker` | `password` | `AMQP_PASSWORD` |
| 51 | `learnhub-demo` | `password` | `DEMO_PASSWORD` (optional) |

### Objects generated by Kubernetes

| No. | Object | Purpose |
| ---: | --- | --- |
| 52 | Pods | Run one application or infrastructure replica per workload. The bootstrap Job creates Pods for its execution attempts. |
| 53 | ReplicaSets | Manage Deployment revisions and their Pods. |
| 54 | ControllerRevisions | Record revisions for the StatefulSets. |
| 55 | EndpointSlices | Track Service backend addresses and readiness. |
| 56 | PersistentVolumes | Back the three PVCs with storage on the WSL node. |
| 57 | `default` ServiceAccount | The namespace's default identity. LearnHub pods disable automatic token mounting. |
| 58 | `kube-root-ca.crt` ConfigMap | The Kubernetes API CA bundle published to the namespace. |

## 4. Prerequisites

### 4.1. Select the DEV release

Install [Helm 4](https://helm.sh/docs/intro/install/) in WSL so that `sudo helm` can use the K3s admin kubeconfig. The chart was validated with Helm 4.3.1. Define these shell variables in each terminal where you use them.

#### Set the chart path, namespace, release name, and DEV values

```sh
chart=infra/helm/learnhub
values="$chart/values-dev.yaml"
namespace=learnhub-dev
release=learnhub
```

The chart's `values.yaml` contains shared resources, storage sizes, and runtime settings. Use the environment values file for image references, registry settings, and environment-specific overrides.

### 4.2. Build or import images for local DEV

DEV uses locally imported DHI-based images with `imagePullPolicy: Never`. Skip building or importing images that already match the references in the K3s containerd cache. The application image references in the DEV values match the Compose project names.

For a fresh Compose build, create the Git-ignored `.env` from [`.env.example`](../.env.example) and supply the required credentials before running Compose.

#### Authenticate Docker to the DHI registry for missing bases and infrastructure images

```sh
docker login dhi.io
```

#### Build the five application images in Docker

```sh
docker compose build
```

#### Pull the PostgreSQL, MongoDB, and RabbitMQ images into Docker

```sh
docker compose pull postgres mongodb rabbitmq
```

#### Read the exact image references from the rendered chart

```bash
rendered=$(helm template "$release" "$chart" -n "$namespace" -f "$values") &&
  mapfile -t images < <(awk '$1 == "image:" {gsub(/"/, "", $2); print $2}' <<< "$rendered" | sort -u)
```

#### Confirm the images are available in Docker

```bash
docker image inspect "${images[@]}" >/dev/null
```

#### Import the image set into K3s containerd

```bash
(set -o pipefail; docker save "${images[@]}" | sudo k3s ctr images import --platform linux/amd64 -)
```

#### Check the K3s image cache

```sh
sudo k3s ctr images list -q
```

If a pod shows `ErrImageNeverPull`, import the exact reference used by the rendered pod. For a rebuilt application image under the same tag, import it again and restart its Deployment. For a new reference, edit the environment values file and upgrade the Helm release.

#### Restart only the frontend after reimporting its image under the same tag

```sh
sudo k3s kubectl -n "$namespace" rollout restart deployment/frontend
```

### 4.3. Create the namespace and application Secrets

#### Create the namespace if it does not already exist

```sh
sudo k3s kubectl create namespace "$namespace" --dry-run=client -o yaml |
  sudo k3s kubectl apply -f -
```

Use the Secret mapping above to provision credentials. For a fresh install using a trusted Bash-compatible `.env`, this block creates missing Secrets and skips existing ones. Use distinct passwords and a JWT signing key of at least 32 bytes. Set `DEMO_PASSWORD` to seed demo accounts in DEV.

#### Provision missing application Secrets from .env

```bash
(
  set -euo pipefail
  . ./.env

  create_secret() {
    local name=$1 key=$2 value=$3 existing
    existing=$(sudo k3s kubectl -n "$namespace" get secret "$name" --ignore-not-found -o name)
    if [[ -z $existing ]]; then
      printf '%s' "$value" |
        sudo k3s kubectl -n "$namespace" create secret generic "$name" --from-file="$key=/dev/stdin"
    fi
  }

  create_secret learnhub-auth jwt-secret "${JWT_SECRET:?Set JWT_SECRET}"
  create_secret learnhub-postgres-admin password "${POSTGRES_ADMIN_PASSWORD:?Set POSTGRES_ADMIN_PASSWORD}"
  create_secret learnhub-users-db password "${USERS_DB_PASSWORD:?Set USERS_DB_PASSWORD}"
  create_secret learnhub-courses-db password "${COURSES_DB_PASSWORD:?Set COURSES_DB_PASSWORD}"
  create_secret learnhub-enrollments-db password "${ENROLLMENTS_DB_PASSWORD:?Set ENROLLMENTS_DB_PASSWORD}"
  create_secret learnhub-mongo-admin password "${MONGO_ADMIN_PASSWORD:?Set MONGO_ADMIN_PASSWORD}"
  create_secret learnhub-notifications-db password "${NOTIFICATIONS_DB_PASSWORD:?Set NOTIFICATIONS_DB_PASSWORD}"
  create_secret learnhub-broker password "${AMQP_PASSWORD:?Set AMQP_PASSWORD}"
  if [[ -n ${DEMO_PASSWORD:-} ]]; then
    create_secret learnhub-demo password "$DEMO_PASSWORD"
  fi
)
```

#### Confirm the required Secret names exist

```sh
sudo k3s kubectl -n "$namespace" get secrets -o name
```

## 5. Deploy and verify

### 5.1. Validate and install or upgrade the Helm release

#### Lint the chart with DEV values

```sh
helm lint "$chart" -f "$values"
```

#### Render the DEV resources locally

```sh
helm template "$release" "$chart" -n "$namespace" -f "$values"
```

#### Run a server-side dry run of the Helm release

```sh
sudo helm upgrade --install "$release" "$chart" \
  --kubeconfig /etc/rancher/k3s/k3s.yaml --namespace "$namespace" \
  -f "$values" --dry-run=server
```

#### Install or upgrade LearnHub and wait for the bootstrap Job

```sh
sudo helm upgrade --install "$release" "$chart" \
  --kubeconfig /etc/rancher/k3s/k3s.yaml --namespace "$namespace" \
  -f "$values" --wait --wait-for-jobs --timeout 10m
```

### 5.2. Check the release and all eight workloads

#### Check release status

```sh
sudo helm status "$release" --kubeconfig /etc/rancher/k3s/k3s.yaml --namespace "$namespace"
```

#### Review workload readiness, bootstrap completion, and bound storage

```sh
sudo k3s kubectl -n "$namespace" get deployment,statefulset,job,pod,svc,pvc
```

Expect five Deployments and three StatefulSets with one ready replica each, the bootstrap Job to show `Complete` on a fresh install, and all three PVCs to be `Bound`.

### 5.3. Open LearnHub and verify routing

#### Forward localhost port 18080 to the frontend Service

```sh
sudo k3s kubectl -n "$namespace" port-forward --address 127.0.0.1 svc/frontend 18080:8080
```

Open [http://127.0.0.1:18080](http://127.0.0.1:18080) or run these checks from another terminal while port-forwarding is active.

#### Check frontend liveness

```sh
curl --fail --silent --show-error http://127.0.0.1:18080/health/live
```

#### Check routing from Nginx to the Courses API

```sh
curl --fail --silent --show-error http://127.0.0.1:18080/api/courses/catalog
```

### 5.4. Test the end-to-end workflow

Use the demo password supplied when the DEV database was seeded. The test reads `DEMO_PASSWORD` from the shell environment or `.env`. It creates test accounts, a course, and enrollment records in DEV.

#### Run the instructor-to-student smoke test

```sh
LEARNHUB_URL=http://127.0.0.1:18080 python3 tests/smoke.py
```

| Demo role | Email |
| --- | --- |
| Instructor | `instructor@learnhub.example.com` |
| Student | `student@learnhub.example.com` |

## 6. Stop and restart

### 6.1. Close the frontend port-forward

Press `Ctrl+C` in the terminal running the port-forward.

### 6.2. Uninstall the application release

Helm removes the release-managed workloads and configuration. The StatefulSets retain their PVCs. The namespace, existing Secrets, and storage class are provisioned separately.

#### Stop LearnHub by uninstalling the Helm release

```sh
sudo helm uninstall "$release" --kubeconfig /etc/rancher/k3s/k3s.yaml --namespace "$namespace" --wait
```

#### Verify that workloads are gone and the PVCs are bound

```sh
sudo k3s kubectl -n "$namespace" get deployment,statefulset,pod,pvc
```

#### Confirm the Secrets are still present

```sh
sudo k3s kubectl -n "$namespace" get secrets -o name
```

### 6.3. Reinstall the release

Run the [install command](#install-or-upgrade-learnhub-and-wait-for-the-bootstrap-job) again and repeat the frontend checks. The StatefulSets reuse their existing volumes. A fresh release with bootstrap enabled runs the idempotent PostgreSQL initialization Job again.

## Adopt an existing DEV deployment

For the namespace previously installed with raw manifests, check that its PostgreSQL bootstrap Job completed and that the PVCs are bound. Back up any data you need to keep. The chart uses the same StatefulSet and claim names. Adopting the release puts the matching Kubernetes objects under Helm ownership, so future upgrades and uninstalls manage those objects.

### Check the previous bootstrap and persistent volume claims

```sh
sudo k3s kubectl -n "$namespace" get job/postgres-bootstrap-v1,pvc
```

For this migration, use a separate values override with `bootstrap.enabled: false` because the existing database is already initialized. Pass the override on every upgrade of this release. An initialized database and the existing application Secrets are prerequisites for this path. Use Helm's client-side apply for adoption to handle fields previously managed by `kubectl apply`.

### Set up a local values override for the existing database

```sh
mkdir -p .local
cat > .local/learnhub-existing-data.yaml <<'YAML'
bootstrap:
  enabled: false
YAML
```

### Preview the adoption of existing resources

```sh
sudo helm upgrade --install "$release" "$chart" \
  --kubeconfig /etc/rancher/k3s/k3s.yaml --namespace "$namespace" \
  -f "$values" -f .local/learnhub-existing-data.yaml \
  --take-ownership --server-side=false --dry-run=server
```

### Adopt the existing DEV resources after reviewing the preview

```sh
sudo helm upgrade --install "$release" "$chart" \
  --kubeconfig /etc/rancher/k3s/k3s.yaml --namespace "$namespace" \
  -f "$values" -f .local/learnhub-existing-data.yaml \
  --take-ownership --server-side=false --wait --timeout 10m
```

After adoption, use the usual `helm upgrade --install` command with both values files. Verify the existing PVCs and run the smoke test. When deliberately changing the bootstrap image or SQL on a release that manages the Job, increment `bootstrap.revision` because Kubernetes treats a Job's pod template as immutable. Check PostgreSQL compatibility before changing the image for an existing volume.

## PROD deployment

Use [PROD values](../infra/helm/learnhub/values-prod.yaml) with `learnhub-prod`. Set the tested application image digests. Create the namespace, the application Secrets listed above, and the `learnhub-app-pull` and `dhi-pull` registry Secrets of type `kubernetes.io/dockerconfigjson`. Confirm the `local-path` provisioner uses the approved EBS-backed data path before applying the [retaining storage class](../infra/helm/learnhub-local-retain.yaml).

### Provision the PROD storage class before the first install

```sh
sudo k3s kubectl apply -f infra/helm/learnhub-local-retain.yaml
```

Use the DEV validation and install commands with `namespace=learnhub-prod` and `values="$chart/values-prod.yaml"`.

## Docker Compose baseline

For the Compose baseline, configure `.env` and [authenticate Docker to the DHI registry](#authenticate-docker-to-the-dhi-registry-for-missing-bases-and-infrastructure-images).

### Run the Compose stack and wait for health checks

```sh
docker compose up --build -d --wait
```

The Compose frontend is available at [http://localhost:8080](http://localhost:8080) by default.
