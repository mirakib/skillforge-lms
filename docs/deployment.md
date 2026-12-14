# LearnHub Helm deployment on K3s

Run the commands from the repository root in **WSL Bash**. Start at [Prerequisites](#4-prerequisites) for a fresh cluster. Use [Adopt an existing DEV deployment](#adopt-an-existing-dev-deployment) for a namespace previously deployed with the raw manifests.

## 1. Cluster overview

The cluster details below were verified on 9 December 2026.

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
| Frontend access | Traefik on the DEV node's HTTP port 80. The [deploy script](#5-deploy-and-verify) prints the URL. |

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

**Deployment `frontend` · 1 replica · HTTP `8080` via Service `frontend`.** Nginx serves the React UI and routes `/api/*` to the four APIs over cluster DNS. The `learnhub-nginx` ConfigMap supplies the routes. Startup, liveness, and readiness all check `/health/live`. The Traefik Ingress sends browser requests to `frontend:8080`.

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

Each Service uses TCP. The `learnhub` Ingress uses class `traefik` and sends the `/` prefix to the frontend Service's `http` port. K3s ServiceLB publishes Traefik on the node.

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
| 34 | `frontend` | Namespace pods and, when Ingress is enabled, Traefik pods in `kube-system` to frontend 8080. Frontend to API pods on 8000. |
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

### 4.1. Prepare K3s and Helm

Use a dedicated systemd-based Linux VM on a private network with outbound HTTPS. Install Bash, curl, and [Helm 4](https://helm.sh/docs/intro/install/) in the guest. The chart was validated with Helm 4.3.1. From the repository root, run `sudo bash infra/dev/bootstrap-k3s.sh`. The script pins the K3s release and installer and uses bundled SQLite, Traefik, and ServiceLB.

The bootstrap enables Kubernetes Secrets encryption at rest and restricts the admin kubeconfig to root. Keep the kubeconfig and node token on the VM. Capture the bootstrap output and the single `Ready` node for the DEV provisioning record. [Bootstrap script](../infra/dev/bootstrap-k3s.sh) · [Redmine #660773](https://redmine.bjitgroup.com/issues/660773)

If the DEV node was installed with `--disable=traefik` and `--disable=servicelb`, remove those flags from its K3s service configuration. For a service generated by the old bootstrap, use `sudo systemctl edit --full k3s` and ensure the final argument has no trailing continuation. Then run `sudo systemctl restart k3s`. If you use a K3s config file, also remove `traefik` and `servicelb` from its `disable` list. Traefik needs TCP ports 80 and 443 on the private DEV VM.

#### Shell variables for manual maintenance and adoption commands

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

## 5. Deploy and verify

### 5.1. Install or upgrade DEV

```sh
bash infra/dev/deploy.sh
```

The script checks Traefik, imports missing images from Docker, and creates the namespace and missing application Secrets. For missing credentials, it reads the trusted, Bash-compatible `.env` in the repository root. Use distinct passwords and a JWT signing key of at least 32 bytes. Set `DEMO_PASSWORD` on the first deployment if you want seeded demo accounts. Existing Secrets and PVCs are reused. For custom chart settings, pass `--values FILE`. The script also reuses values recorded by the previous Helm release.

After rebuilding application images under the same tags, run `bash infra/dev/deploy.sh --refresh-images` to reimport the images and restart the application Deployments. Make sure all the chart's image references are available in Docker before refreshing.

### 5.2. Check the release and all eight workloads

#### Check release status

```sh
sudo helm status "$release" --kubeconfig /etc/rancher/k3s/k3s.yaml --namespace "$namespace"
```

#### Review workload readiness, bootstrap completion, and bound storage

```sh
sudo k3s kubectl -n "$namespace" get deployment,statefulset,job,pod,svc,pvc,ingress
```

Expect five Deployments and three StatefulSets with one ready replica each, the bootstrap Job to show `Complete` on a fresh install, and all three PVCs to be `Bound`.

### 5.3. Open LearnHub and verify routing

Open the URL printed by the script from a browser that can reach the DEV node. By default the route accepts the node IP directly. To use a hostname, set `ingress.host` in a values override and map the hostname to the printed Traefik IP using DNS or your client's hosts file.

The script checks `/`, `/health/live`, and `/api/courses/catalog` through Traefik. To repeat those checks, set `LEARNHUB_URL` to the printed URL and run the following.

```sh
curl --fail --silent --show-error "$LEARNHUB_URL/health/live"
curl --fail --silent --show-error "$LEARNHUB_URL/api/courses/catalog"
```

### 5.4. Test the end-to-end workflow

Use the demo password supplied when the DEV database was seeded. The test reads `DEMO_PASSWORD` from the shell environment or `.env`. It creates test accounts, a course, and enrollment records in DEV.

#### Run the instructor-to-student smoke test

```sh
LEARNHUB_URL="$LEARNHUB_URL" python3 tests/smoke.py
```

| Demo role | Email |
| --- | --- |
| Instructor | `instructor@learnhub.example.com` |
| Student | `student@learnhub.example.com` |

### 5.5. Verify DEV from a GitHub Actions self-hosted runner

Install the Linux x64 runner inside the Ubuntu WSL2 guest that hosts K3s. Use a dedicated Linux account for the runner. The job needs Git, curl, Python 3, outbound HTTPS to GitHub, and access to the DEV Traefik URL. Keep cluster administration in the VM's admin account.

On Ubuntu 26.04, install `libicu78` if the runner's ICU dependency is missing. From the Ubuntu administrator shell, create the account once and switch to it.

```bash
sudo apt-get install -y --no-install-recommends libicu78
sudo adduser --disabled-password --gecos '' learnhub-runner
sudo -iu learnhub-runner
```

Place the runner files in the Linux account's home directory. The following download uses the Linux x64 `2.338.2` release. If GitHub shows a newer package, use its download URL and matching checksum. [Runner release and checksums](https://github.com/actions/runner/releases/tag/v2.338.2)

```bash
mkdir -p ~/actions-runner
cd ~/actions-runner
archive=actions-runner-linux-x64-2.338.2.tar.gz
curl --fail --location --output "$archive" \
  "https://github.com/actions/runner/releases/download/v2.338.2/$archive" &&
  printf '%s  %s\n' baebf204307bac6193480852732f0aba2ae97b6c5597c244f4d5558390147c40 "$archive" |
    sha256sum --check &&
  tar -xzf "$archive"
```

In `mirakib/skillforge-lms`, open **Settings → Actions → Runners → New self-hosted runner**. Select **Linux → x64** and copy a fresh one-hour registration token. Paste it at the hidden prompt in the Ubuntu runner account's shell. [GitHub runner registration](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/add-runners)

```bash
read -rsp 'GitHub runner registration token: ' runner_registration_token
printf '\n'
./config.sh --unattended --url https://github.com/mirakib/skillforge-lms \
  --token "$runner_registration_token" --name learnhub-dev-wsl --labels learnhub-dev
unset runner_registration_token
```

After registration, exit the runner account's shell and enter the following from the Ubuntu administrator account. Keep the WSL guest running when dispatching a job, since its systemd services depend on the guest being active. [GitHub runner service](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/configure-the-application) · [WSL systemd](https://learn.microsoft.com/windows/wsl/systemd)

```bash
sudo -i
cd /home/learnhub-runner/actions-runner
./svc.sh install learnhub-runner
./svc.sh start
./svc.sh status
exit
```

In GitHub, confirm `learnhub-dev-wsl` is **Idle** and carries the `learnhub-dev` label. Under **Settings → Environments**, create `dev`, restrict deployments to `main`, and add `LEARNHUB_URL` as a variable and `DEMO_PASSWORD` as a secret. Use the password that seeded the DEV demo accounts. For the default ingress on the same WSL guest, use `http://127.0.0.1` once its `/health/live` endpoint works from the runner account. For a custom ingress, use the URL printed by the DEV deploy script and verify it from inside Ubuntu. [GitHub environment settings](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

After [the workflow](../.github/workflows/verify-dev.yml) reaches `main`, run **Actions → Verify LearnHub DEV → Run workflow**. The job exercises the deployed DEV app and creates smoke-test records. To install or upgrade the DEV app, follow [Deploy and verify](#5-deploy-and-verify).

### 5.6. Deploy ECR releases from GitHub Actions

Run [Deploy LearnHub](../.github/workflows/learnhub-deploy.yml) manually from `main`. It selects images with source changes or a saved digest that is missing from ECR, builds or pulls and scans the selected images, and carries forward the verified digests for the rest. When ECR repositories are recreated empty, the next run republishes all eight images. For the first release, `LEARNHUB_BOOTSTRAP_RUN_ID` can point to a successful run of the retired ECR publisher on `main`. Without an available baseline the workflow builds or pulls all eight images. A Critical finding fails the affected image job.

The DEV job checks the K3s API, ingress and ECR before Helm runs. Any HTTP status can establish transport reachability for an empty ingress. After Helm, the job verifies all eight image references and runs the instructor-to-student smoke test. The runner uses the existing DEV demo password.

Prepare the DEV runner once from the Ubuntu admin account.

- Apply [runner-access.yaml](../infra/dev/runner-access.yaml). Store the `learnhub-deploy-token` ServiceAccount token and its CA in a kubeconfig for `https://127.0.0.1:6443`. Place it at `~learnhub-runner/.kube/learnhub-dev`, owned by `learnhub-runner` with mode `0600`. Keep the kubeconfig in the guest.
- Install [ecr-pull-password.sh](../infra/dev/ecr-pull-password.sh) as the root-owned executable `/usr/local/sbin/learnhub-dev-ecr-password`. Use `visudo` to allow `learnhub-runner` to call that exact executable with no arguments as the local AWS operator account. Set `LEARNHUB_ECR_AUTH_USER` in the GitHub `dev` environment to that Ubuntu username. The helper restricts the assumed AWS session to pulls from the project's ECR repositories.
- Keep `LEARNHUB_URL` and `DEMO_PASSWORD` configured in the `dev` environment. Prepare the DEV namespace and application Secrets with the [initial install](#51-install-or-upgrade-dev).

Select **Promote the DEV-verified release to PROD through SSM** when the approved release should go to both environments. The `production` environment must be restricted to `main`. Configure `PROD_INSTANCE_ID` and `PROD_RELEASE_BUCKET` from the Terraform deployment. Supply the approved operator credentials as environment secrets `AWS_PROD_ACCESS_KEY_ID` and `AWS_PROD_SECRET_ACCESS_KEY`, plus `AWS_PROD_SESSION_TOKEN` for temporary credentials.

Before staging a PROD bundle, the job requires an online SSM agent and an available version of the project deployment document. The command reads the versioned S3 bundle, verifies its checksum, installs the DEV-tested digests, and checks the UI, liveness, and catalog from the node. With `create_deployment_document = false`, use the manual Session Manager path in [PROD deployment](#prod-deployment).

## 6. Stop and restart

### 6.1. Uninstall the application release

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

### 6.2. Reinstall the release

Run `bash infra/dev/deploy.sh` again and repeat the frontend checks. The StatefulSets reuse their existing volumes. For an adopted deployment, the script skips PostgreSQL bootstrap when the original ConfigMap and completed bootstrap Job are present alongside the bound PostgreSQL claim. A fresh release otherwise uses the chart's bootstrap settings. Pass any custom values again after uninstalling, since the prior release values are removed.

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

After adoption, use `bash infra/dev/deploy.sh` for upgrades. The script reuses the previous release's `bootstrap.enabled` setting. Verify the existing PVCs and run the smoke test. When deliberately changing the bootstrap image or SQL on a release that manages the Job, increment `bootstrap.revision` because Kubernetes treats a Job's pod template as immutable. Check PostgreSQL compatibility before changing the image for an existing volume.

## PROD deployment

Provision AWS Singapore and bootstrap the node from the [Terraform guide](../infra/terraform/run-instruction.md). Cloud-init installs K3s and Helm and prepares `learnhub-prod` and the EBS-backed retaining StorageClass.

With `create_deployment_document = false`, use Session Manager to install the shared chart with [PROD values](../infra/helm/learnhub/values-prod.yaml). Supply the eight approved private ECR image digests and create the application Secrets in `learnhub-prod` from Parameter Store. The EC2 bootstrap configures ECR authentication on the node. For the optional SSM Run Command deployment, the Academy must authorize the custom document and version-specific reads of the S3 release bundle.

Set the approved HTTPS hostname and client ranges in the Terraform inputs and seed its TLS parameters before releasing. Point DNS at the approved endpoint and verify that the login rate limiter sees the correct client source IP behind Traefik.

## Docker Compose baseline

For the Compose baseline, configure `.env` and [authenticate Docker to the DHI registry](#authenticate-docker-to-the-dhi-registry-for-missing-bases-and-infrastructure-images).

### Run the Compose stack and wait for health checks

```sh
docker compose up --build -d --wait
```

The Compose frontend is available at [http://localhost:8080](http://localhost:8080) by default.
