# LearnHub deployment on WSL K3s

Run the commands from the repository root in **WSL Bash**. For the existing cluster, start at [Deploy and verify](#5-deploy-and-verify). For a fresh cluster, start at [Prerequisites](#4-prerequisites).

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
| DEV manifests | [`infra/k8s/dev`](../infra/k8s/dev/kustomization.yaml) |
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

The replica counts describe the desired state after applying the DEV manifests.

### Namespace and workloads

CPU and memory limits below apply to the main container. The eight long-running workloads have a combined memory limit of 2336 MiB. The [resource budget](../infra/k8s/dev/resource-budget.patch.yaml) also sets requests and init-container limits.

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
| 25 | `learnhub-settings-<hash>` | Kustomize-generated application settings from `app.env` |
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

Complete this section for a fresh setup. On the existing WSL cluster, the image cache, namespace, and Secrets have already been provisioned.

### 4.1. Build and import the local images

[DEV `images.env`](../infra/k8s/dev/images.env) holds the eight image references. Change an image name or tag in that file. [`app.env`](../infra/k8s/dev/app.env) holds the non-secret application settings.

If any image is missing from Docker, configure the local `.env` from [`.env.example`](../.env.example) before using Compose to build or pull it.

#### Sign in to the Docker Hardened Images registry

```sh
docker login dhi.io
```

#### Build the five LearnHub application images

```sh
docker compose build
```

#### Pull PostgreSQL, MongoDB, and RabbitMQ into Docker

```sh
docker compose pull postgres mongodb rabbitmq
```

Keep the same Bash terminal open for the next three commands so the image list remains available.

#### Read the exact image references from images.env

```bash
mapfile -t images < <(sed -n 's/^[A-Z_][A-Z_0-9]*=//p' infra/k8s/dev/images.env)
```

#### Verify every image is available in Docker

```bash
docker image inspect "${images[@]}" >/dev/null
```

#### Copy the images from Docker into K3s containerd

```bash
(set -o pipefail; docker save "${images[@]}" | sudo k3s ctr images import --platform linux/amd64 -)
```

#### List the images available to K3s

```sh
sudo k3s ctr images list -q
```

An `ErrImageNeverPull` status means K3s could not find the image reference used by the workload. Check the rendered reference and reimport the matching image.

#### Restart a Deployment after reimporting a rebuilt image with the same tag

```sh
sudo k3s kubectl -n learnhub-dev rollout restart deployment/frontend
```

Replace `frontend` with the Deployment you rebuilt. For a new tag, update `images.env` and apply the manifests.

### 4.2. Set up the namespace and Secrets

#### Create the LearnHub DEV namespace

```sh
sudo k3s kubectl apply -f infra/k8s/dev/namespace.yaml
```

Use the inventory's Secret mapping if you provision credentials yourself. If your values are in a trusted, Bash-compatible `.env`, run the next block to create any missing Secrets. Use distinct passwords and a JWT signing key of at least 32 bytes.

#### Create missing Kubernetes Secrets from .env

```bash
(
  set -euo pipefail
  . ./.env

  create_secret() {
    local name=$1 key=$2 value=$3 existing
    existing=$(sudo k3s kubectl -n learnhub-dev get secret "$name" --ignore-not-found -o name)
    if [[ -z $existing ]]; then
      printf '%s' "$value" |
        sudo k3s kubectl -n learnhub-dev create secret generic "$name" --from-file="$key=/dev/stdin"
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
sudo k3s kubectl -n learnhub-dev get secrets -o name
```

## 5. Deploy and verify

### 5.1. Apply the manifests

#### Render the DEV manifests with the image references and application settings

```sh
sudo k3s kubectl kustomize infra/k8s/dev
```

#### Validate the manifests against the API server

```sh
sudo k3s kubectl apply --dry-run=server -k infra/k8s/dev
```

#### Deploy or update LearnHub in learnhub-dev

```sh
sudo k3s kubectl apply -k infra/k8s/dev
```

### 5.2. Verify workload and storage readiness

#### Wait for PostgreSQL database and role initialization

```sh
sudo k3s kubectl -n learnhub-dev wait --for=condition=complete job/postgres-bootstrap-v1 --timeout=10m
```

#### Wait for the eight application and infrastructure pods

```sh
sudo k3s kubectl -n learnhub-dev wait --for=condition=Ready pod \
  -l 'app.kubernetes.io/component in (frontend,users,courses,enrollments,notifications,postgres,mongodb,rabbitmq)' \
  --timeout=5m
```

#### Check replica counts, Service ports, and PVC status

```sh
sudo k3s kubectl -n learnhub-dev get deployment,statefulset,job,pod,svc,pvc
```

Expect all eight workloads to have one ready replica, the Job to show `Complete`, and all three PVCs to show `Bound`.

### 5.3. Open the frontend and verify routing

#### Forward localhost port 18080 to the frontend Service

```sh
sudo k3s kubectl -n learnhub-dev port-forward --address 127.0.0.1 svc/frontend 18080:8080
```

Leave the port-forward running in the first terminal. Open [http://127.0.0.1:18080](http://127.0.0.1:18080) or run the next commands from a second terminal.

#### Check the frontend liveness endpoint

```sh
curl --fail --silent --show-error http://127.0.0.1:18080/health/live
```

#### Check that the frontend proxies requests to the Courses API

```sh
curl --fail --silent --show-error http://127.0.0.1:18080/api/courses/catalog
```

### 5.4. Test the end-to-end workflow

The demo password must match the value used by the DEV demo Secret when the database was seeded. The [smoke test](../tests/smoke.py) reads it from `DEMO_PASSWORD` in the shell environment or from `.env`. It creates test users, a course, and enrollment records in DEV.

#### Run the optional instructor-to-student smoke test

```sh
LEARNHUB_URL=http://127.0.0.1:18080 python3 tests/smoke.py
```

| Demo role | Email |
| --- | --- |
| Instructor | `instructor@learnhub.example.com` |
| Student | `student@learnhub.example.com` |

## 6. Stop and restart

### 6.1. Close the browser access tunnel

Press `Ctrl+C` in the terminal running the port-forward.

### 6.2. Stop the application workloads

Remove the Deployments first, then the StatefulSets. This stops LearnHub and preserves the K3s node, namespace, bootstrap Job, Secrets, and persistent data for the next run.

#### Remove the frontend and four API Deployments

```sh
sudo k3s kubectl -n learnhub-dev delete deployment frontend users courses enrollments notifications --ignore-not-found
```

#### Remove the database and broker StatefulSets while retaining their PVCs

```sh
sudo k3s kubectl -n learnhub-dev delete statefulset postgres mongodb rabbitmq --ignore-not-found
```

### 6.3. Verify shutdown and retained resources

#### Verify the LearnHub workload controllers and running pods are gone

```sh
sudo k3s kubectl -n learnhub-dev get deployment,statefulset,pod
```

#### Verify the bootstrap Job and bound PVCs are still present

```sh
sudo k3s kubectl -n learnhub-dev get job,pvc
```

#### Verify the Secrets needed for the next start are still present

```sh
sudo k3s kubectl -n learnhub-dev get secrets -o name
```

Expect zero running LearnHub pods, three bound PVCs, and the Secrets from the inventory. Completed bootstrap Pods can still appear in the listing.

### 6.4. Restart from the manifests

#### Recreate the eight workloads with their existing configuration and PVCs

```sh
sudo k3s kubectl apply -k infra/k8s/dev
```

Repeat the [readiness checks](#52-verify-workload-and-storage-readiness) and [port-forward steps](#53-open-the-frontend-and-verify-routing). The completed bootstrap Job remains available. If you change `POSTGRES_IMAGE`, review compatibility with the existing volume and recreate the bootstrap Job because its pod template is immutable.

## Other deployment modes

### Docker Compose baseline

Configure `.env` and [sign in to the Docker Hardened Images registry](#sign-in-to-the-docker-hardened-images-registry) before starting the Compose project.

#### Start the Compose stack and wait for its services to be ready

```sh
docker compose up --build -d --wait
```

The Compose frontend is available at [http://localhost:8080](http://localhost:8080) by default.

### PROD manifests

The [PROD configuration](../infra/k8s/prod/kustomization.yaml) uses separate registry image settings and a retaining storage class. Set the DEV-tested image digests and confirm the provisioner data path is on approved EBS storage before provisioning persistent volumes.
