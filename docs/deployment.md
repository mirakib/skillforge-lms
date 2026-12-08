# Local deployment and verification

## Docker Compose

Copy `.env.example` to `.env` and set distinct credentials. Use a JWT signing key of at least 32 bytes. Set an optional `DEMO_PASSWORD` to seed the instructor account, student account, and eleven published courses.

```sh
docker login dhi.io
docker compose up --build -d --wait
```

The frontend is available at `http://localhost:8080` by default.

## Local K3s in WSL

Run these commands from the repository root in WSL Bash. [`images.env`](../infra/k8s/dev/images.env) lists the eight images for DEV. Its application references match the images built by Compose. Kustomize reads the file and sets the image fields for the app, data, and bootstrap containers. [`app.env`](../infra/k8s/dev/app.env) configures the running services.

First confirm the selected images are available in Docker. On an amd64 WSL node, import them into the K3s containerd cache with their exact tags.

```bash
set -o pipefail
mapfile -t images < <(sed -n 's/^[A-Z_][A-Z_0-9]*=//p' infra/k8s/dev/images.env)
docker image inspect "${images[@]}" >/dev/null
docker save "${images[@]}" | sudo k3s ctr images import --platform linux/amd64 -
sudo k3s ctr images list -q
```

DEV uses `imagePullPolicy: Never` for the LearnHub workloads. An `ErrImageNeverPull` status means the rendered reference is missing from the K3s cache. Check the reference in the render and import the matching Docker image again.

Create the namespace and provision the Secrets below before the first deployment. The application uses the same credential values as Compose when supplied with the corresponding values from `.env`. Keep the Secrets in the namespace and their values outside Git.

```sh
sudo k3s kubectl apply -f infra/k8s/dev/namespace.yaml
```

| Kubernetes Secret | Key | Compose variable |
| --- | --- | --- |
| `learnhub-auth` | `jwt-secret` | `JWT_SECRET` |
| `learnhub-postgres-admin` | `password` | `POSTGRES_ADMIN_PASSWORD` |
| `learnhub-users-db` | `password` | `USERS_DB_PASSWORD` |
| `learnhub-courses-db` | `password` | `COURSES_DB_PASSWORD` |
| `learnhub-enrollments-db` | `password` | `ENROLLMENTS_DB_PASSWORD` |
| `learnhub-mongo-admin` | `password` | `MONGO_ADMIN_PASSWORD` |
| `learnhub-notifications-db` | `password` | `NOTIFICATIONS_DB_PASSWORD` |
| `learnhub-broker` | `password` | `AMQP_PASSWORD` |
| `learnhub-demo` | `password` | `DEMO_PASSWORD` (optional) |

```sh
sudo k3s kubectl apply -k infra/k8s/dev
sudo k3s kubectl -n learnhub-dev wait --for=condition=complete job/postgres-bootstrap-v1 --timeout=10m
sudo k3s kubectl -n learnhub-dev get pods,svc,pvc
sudo k3s kubectl -n learnhub-dev port-forward svc/frontend 18080:8080
```

The frontend is available at `http://127.0.0.1:18080` while the port-forward runs. Check `/health/live` and `/api/courses/catalog` through that address. For the full workflow, run `LEARNHUB_URL=http://127.0.0.1:18080 python3 tests/smoke.py` with the same demo password used in the DEV Secret.

If you rebuild an application image under the same tag, import it again and run `sudo k3s kubectl -n learnhub-dev rollout restart deployment/<service>` for the affected service. An image reference change in `images.env` updates the pod template on the next apply.

The PostgreSQL StatefulSet and bootstrap Job share `POSTGRES_IMAGE`. When changing that reference on an existing deployment, recreate the bootstrap Job because Kubernetes treats its pod template as immutable. Confirm the image is compatible with the existing PostgreSQL volume before applying.

## Demo accounts

| Role | Email |
| --- | --- |
| Instructor | `instructor@learnhub.example.com` |
| Student | `student@learnhub.example.com` |

Both use the demo password set before the first seed.

## PROD manifests

The [PROD configuration](../infra/k8s/prod/kustomization.yaml) keeps its separate registry image settings and retaining storage class. Set the DEV-tested image digests and confirm the provisioner data path is on approved EBS storage before provisioning persistent volumes.
