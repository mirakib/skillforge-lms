# Run and deploy LearnHub

**Version 2.2 · 24 December 2026 · Manual versioned releases and v1.0.0 verification**

The [v1.0.0 release declaration](09-release-declaration.md) records the checked DEV and PROD revisions, eight image digests, and scan evidence. To recover an already tagged release that stopped before promotion, diagnose the failed stage and re-run the original workflow during the approved window. The version field is for new release tags. [Preflight and recovery guidance](06-runbook.md#release-to-dev-and-promote-to-prod)

| I want to | Start here |
|---|---|
| Open an existing deployment | [Open and check LearnHub](#open-and-check-learnhub) |
| Run LearnHub on my own machine | [Run locally with Docker Compose](#run-locally-with-docker-compose) |
| Publish a release or deploy to DEV and PROD | [Run the workflow](#run-the-workflow) |
| Make a decision on a held release | [Review a security hold](#review-a-security-hold) |
| Set up a repository, cluster, or runner for the first time | [Configure GitHub variables and secrets](#configure-github-variables-and-secrets) · [One-time cluster and runner setup](#one-time-cluster-and-runner-setup) |

## Run the workflow

**Workflow** `LearnHub CI and ECR Publishing` (`.github/workflows/pipeline.yml`). Its source, image, release, and deployment workflows are called automatically. [GitHub Actions workflow](https://github.com/mirakib/skillforge-lms/actions/workflows/pipeline.yml)

### Before you start

- [ ] Put the app or chart changes you want to deploy on **`main`**. The manual run takes its source from the selected branch.
- [ ] Sign in as the **repository owner** to request a release, deploy it, or record a security decision. The owner is **`mirakib`**.
- [ ] For a deployment, check that the WSL GitHub runner is **online**. The required runner labels are **`learnhub-dev`** and **`learnhub-prod-verify`** for the respective environments.
- [ ] For PROD, confirm the EC2 instance in **`PROD_INSTANCE_ID`** is running and the runner's private Kubernetes connection is available. The configured weekday schedule is **09:00–17:00 Asia/Dhaka**, with configured holidays excluded.
- [ ] For a first-time setup, complete the [GitHub configuration](#configure-github-variables-and-secrets) and [cluster setup](#one-time-cluster-and-runner-setup).

### Start a run from GitHub

1. Open the workflow page, click **Run workflow**, and select **`main`**. [GitHub manual-run instructions](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow#running-a-workflow)
2. Choose **`build`**, enter an unused **Release Version** such as `v1.0.0`, and leave the review fields blank. Use `vMAJOR.MINOR.PATCH`.
3. Choose an option under **Deployment After Release Verification**. All four security scans are enabled by default. Adjust the scan inputs only when the release review calls for it.
4. Click **Run workflow** at the bottom of the form. Open the new run and follow its **Summary** and job results.

| Goal | **Mode** | **Deployment After Release Verification** | Expected result |
|---|---|---|---|
| Build and publish a verified ECR release | `build` | `publish-only` **(default)** | Publishes or reuses images and writes the verified release artifact. |
| Deploy to DEV | `build` | `dev` | Publishes or reuses images, syncs DEV, and verifies DEV. |
| Deploy to DEV and PROD | `build` | `dev-and-prod` | Verifies DEV first, then promotes the same eight image digests to PROD and verifies PROD. |
| Exercise recovery on DEV | `build` | `rehearse-dev-rollback` | Requires a healthy DEV baseline and a different candidate. The verification job deliberately fails after the candidate passes smoke checks, then the recovery jobs restore and verify the previous release. |
| Approve a held release | `proceed` | Choose the intended destination | Requires the held run ID and a reason. See [Review a security hold](#review-a-security-hold). |
| Reject a held release | `abort` | `publish-only` | Requires the held run ID and a reason. Records the decision and ends the run. |

| GitHub form field | **Input key** | Default |
|---|---|---|
| **Build or Review a Held Release** | **`mode`** | `build` |
| **Release Version** | **`version`** | Blank. Required for `build`. |
| **Review Run ID for Proceed or Abort** | **`review_run`** | Blank |
| **Reason for Proceeding or Aborting** | **`review_reason`** | Blank |
| **Deployment After Release Verification** | **`deployment`** | `publish-only` |

| Security checkbox | Input key | What runs when enabled |
|---|---|---|
| **Scan Dependencies** | `dependency_scan` | Trivy reports vulnerabilities by severity. Critical findings go to review. |
| **Scan Application Source** | `source_scan` | Semgrep checks the application source. Findings classified as error or critical go to review. |
| **Scan for Secrets with Gitleaks** | `secret_scan` | Gitleaks checks Git history. Review data includes rule IDs and fingerprints. |
| **Scan Container Images** | `image_scan` | Trivy checks all eight release images, including reused ECR digests. Reports include all detected severities. Critical findings go to review. |

- Launch a new manual run to change inputs. GitHub's **Re-run jobs** reuses the original inputs and commit.
- Pull requests and pushes, including merges to `main`, run CI and source security scans. CI scans affected container images when it can access the DHI bases. Fork PRs run the service and source checks using the permissions available to the PR. Publishing and deployment start with a manual run on `main`.

## Follow the run

| Stage | What happens | What to look for |
|---|---|---|
| **Plan CI Run** | Compares the source with the previous release and selects service checks and images. Missing ECR images are also selected. The first publish builds or pulls all eight images. | `Images selected for publishing` in the plan log. |
| **Service Checks** | Checks the selected application code. | The matrix can skip when there are no app changes to test. |
| **Source Security Scans** | Runs the dependency, source, and secret scans. | The summary reports scanner coverage, findings, and artifacts. |
| **Container Checks and Release Publishing** | CI builds and scans affected images locally. A manual release scans the complete candidate, applies the review gate, and pushes selected images with `sha-<commit-SHA>`. | A hold produces **ECR Publishing Held**. An empty release build list can still verify and deploy the existing digests. |
| **Release Verification** | Checks all eight ECR digests and creates the requested version tag with a manifest and SBOMs. | Download **`learnhub-published-release`** and open **`release.json`**. |
| **Deploy and Verify DEV** | Checks the cluster and current release, writes `infra/gitops/releases/dev.json`, waits for Argo CD, and smoke-tests the application. | **Verify Argo Sync and Application Health** succeeds. |
| **Promote and Verify PROD** | Runs after DEV verification passes on a `dev-and-prod` run. Checks the target and writes the same verified image digests to `infra/gitops/releases/production.json`. | **Verify Argo Sync and Application Health** succeeds in PROD. |
| **Write Pipeline Summary** | Reports the scope, tests, scan results, image references, SBOMs, deployment and recovery. | Open the run's **Summary**. Held and failed runs show the available evidence and stage outcomes. |

- **GitHub Actions** writes each environment's desired release to Git. **Argo CD Core** watches that file, renders the Helm chart from its pinned `chart_revision`, and syncs Kubernetes. **Kustomize** configures Argo CD Core during bootstrap. [ApplicationSet](../infra/gitops/applicationset.yaml) · [Argo CD Helm integration](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/)
- **PROD preflight** resolves the current EC2 public IPv4 address from **`PROD_INSTANCE_ID`**. An existing numeric `production` URL also goes through this lookup. The resolved URL is reused for the run's smoke and rollback verification. Scheduled stop/start cycles between runs require no GitHub IP update. If EC2 restarts mid-run, check the next preflight's resolved address.
- **Argo `REVISION`** shows the pinned chart/source commit. Each environment also gets its own later GitOps commit writing the release record. Both GitOps records can point to the same source commit and image digests.
- **PROD approval evidence.** The owner's `dev-and-prod` dispatch authorizes the workflow path, and successful DEV verification gates the PROD job. If the repository's `production` environment has required reviewers, approve the waiting job in the GitHub Actions run and capture that approval separately from a security-hold decision. [Deployment ADR](adr/0008-argo-core-promotion-and-rollback.md)

## Review a security hold

1. Open the held run's **Summary** and find **ECR Publishing Held**. A held run can show a green result. The publishing, release verification, and deployment steps are skipped.
2. Under **Artifacts**, download **`learnhub-review-<source SHA>`** and open **`review.json`**. It lists the release version, scanned commit, scan settings, and findings. The review artifact is retained for **7 days**. [Download GitHub Actions artifacts](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts)
3. Copy the number after **`/actions/runs/`** from the held run's URL. For example, `49977990241` is the numeric ID in [this held run](https://github.com/mirakib/skillforge-lms/actions/runs/49977990241).
4. As the repository owner, open **Run workflow** on **`main`**. Fill in the fields below.

| Form field | Accept the recorded findings for this release | Reject the release |
|---|---|---|
| **Build or Review a Held Release** | `proceed` | `abort` |
| **Release Version** | Leave blank to reuse the held version, or enter that same version. For a legacy hold with no version, enter an unused version. | Leave blank. |
| **Review Run ID for Proceed or Abort** | Number from the held run's URL | The same number |
| **Reason for Proceeding or Aborting** | Your reason for accepting the findings | Your reason for blocking the release |
| **Deployment After Release Verification** | `publish-only`, `dev`, or `dev-and-prod` for the result you want | `publish-only` |
| **Security scan checkboxes** | The decision run uses the scan settings from `review.json`. | The run records the decision and stops. |

- **`proceed` requires `main` to still point to the scanned commit.** If `main` has moved, run the selected scans on the current commit and review that result.
- A proceed decision only accepts the findings from the recorded review. Newly detected findings can hold the next run again.
- If GitHub reports that a decision already exists, use **Re-run jobs** on the original **decision run** to retry it. If the held artifact expired and the commit is still held, the planner requires a new commit for review.
- A clean `build` with **`dev-and-prod`** completes in one workflow run. The example approval and deployment are available in a separate [decision and rollout run](https://github.com/mirakib/skillforge-lms/actions/runs/49979847606).

## Verify, diagnose, and recover

### Check the jobs and artifacts

| What you need | Where to find it |
|---|---|
| Code, chart revision, and exact ECR image references | **Summary → Artifacts → `learnhub-published-release` → `release.json`**. Compare `source_commit` and the `images` map with each environment. |
| Software bills of materials | `sbom/<service>.cdx.json` in **`learnhub-published-release`**. |
| Scan coverage and findings | The run summary and the **`learnhub-source-security`** and **`learnhub-image-checks`** artifacts. |
| Whether the run reused every image | **`learnhub-published-images`** contains `no-new-images.json` when the plan selected no images. |
| Security findings and owner decision | **`learnhub-review-<source SHA>`** contains `review.json`. The decision run saves **`learnhub-decision-<held run ID>`** with `decision.json`. |
| DEV smoke results | **Deploy and Verify DEV → Verify Argo Sync and Application Health**. Checks UI, liveness, and catalog, then runs `tests/smoke.py` for sign-in, course, enrollment, and notification checks. |
| PROD smoke results | **Promote and Verify PROD → Verify Argo Sync and Application Health**. Checks `/`, `/health/live`, and `/api/courses/catalog` after the expected revision and all eight workloads are ready. |
| Current PROD address | **Promote and Verify PROD → Check Cluster and Recovery Point**. Search the log for `PROD ingress for this run`. |

### Verify from each cluster

| Environment | Shell | Namespace and Argo Application |
|---|---|---|
| **DEV** | Ubuntu WSL on the DEV node | `learnhub-dev` |
| **PROD** | Session Manager shell on the PROD EC2 node | `learnhub-prod` |

Run these commands on the chosen node with administrator access. Set **`learnhub_namespace`** to `learnhub-prod` when checking PROD.

```bash
learnhub_namespace=learnhub-dev
sudo k3s kubectl -n argocd get application "$learnhub_namespace" -o wide
sudo k3s kubectl -n "$learnhub_namespace" get deployments,statefulsets,pods,pvc
```

- Expect **`Synced`** and **`Healthy`** in Argo. Match **`REVISION`** with **`source_commit`** in `release.json`.
- Expect all five Deployments and all three StatefulSets to show their expected ready replica count. The default is **`1/1`**.
- For an exact digest comparison, extract `release.json` from the release artifact into the current directory and run this in Bash with `jq` installed. An empty diff means the image references match.

```bash
(
  set -euo pipefail
  expected_images=$(jq -er '.images | to_entries[] | "\(.key) \(.value)"' release.json | sort)
  deployed_images=$(sudo k3s kubectl -n "$learnhub_namespace" get deployments,statefulsets \
    -l app.kubernetes.io/name=learnhub -o json \
    | jq -er '.items[] | "\(.metadata.name) \(.spec.template.spec.containers[0].image)"' | sort)
  diff -u <(printf '%s\n' "$expected_images") <(printf '%s\n' "$deployed_images")
)
```

### Common results and fixes

| Result | What to check or do |
|---|---|
| **Run workflow** is unavailable | Open the entry workflow page, sign in with write access, and check that Actions is enabled. |
| Deployment jobs were skipped | Check the selected **deployment** input, the trigger, and **Release Verification**. An ECR hold skips deployment even if the overall result is green. |
| **Service Checks** skipped or **Images selected for publishing** shows `[]` | Check the commit diff and the previous release artifact. The pipeline can use the existing images and still verify or deploy a release. |
| GitHub is waiting for a runner | Start the WSL guest and GitHub runner service. Check the environment's required label in **Settings → Actions → Runners**. |
| PROD preflight cannot resolve the endpoint | Check the current **`PROD_INSTANCE_ID`**, EC2 state, the **`PROD_AWS_AUTH_USER`** value, and the read-only address helper. Update the instance ID after an EC2 replacement. |
| PROD preflight cannot reach Kubernetes | Check the private PROD connection and the runner's kubeconfig. In the existing WSL setup, check `systemctl status learnhub-prod-kube-tunnel`. |
| DEV smoke test cannot sign in | Check the GitHub **`dev`** secret **`DEMO_PASSWORD`** against the password used when seeding the DEV demo accounts. |
| Argo is slow to pick up a commit | Give the ApplicationSet time to poll Git and reconcile. Check `kubectl -n argocd describe application <application>` and pod events for rollout errors. |
| Workflow cannot commit Helm values | Check that repository rules allow the workflow's GitHub token to commit the environment release record to `main`. |
| Current release fails preflight | Check the currently deployed app, its Git release record, and its smoke endpoint before attempting another promotion. |

### Automatic recovery

- If verification fails after a GitOps update, **Restore Previous Release in Git** restores the earlier record while that failed candidate is still current. **Verify Recovery and Run Smoke Tests** verifies that Argo restored it. For a canceled or interrupted run, inspect the current Git release record and live Argo status before retrying.
- A successful **`rehearse-dev-rollback`** exercise shows an overall failed run because the verification job intentionally failed. Confirm the restore and recovery jobs succeeded and DEV shows the recovered revision.
- The first deploy to an empty cluster has no earlier release to restore. Diagnose and correct a first-install failure before retrying. Database recovery uses its own backup or migration procedure.
- The Checkpoint 3 courses drill exercised a different failure point: the candidate failed readiness, the previous replica kept serving, and the recovered digest matched the baseline. Its 1,331 successful catalog probes are recorded in the checkpoint evidence. [Rollback #660799](https://redmine.bjitgroup.com/issues/660799) · [Checkpoint 3 Evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_3_Evidence)

## Open and check LearnHub

| Environment | Where to open it |
|---|---|
| **Local Docker Compose** | `http://localhost:8080` by default. **`LEARNHUB_PORT`** in `.env` changes the local port. |
| **DEV on WSL** | Use the DEV ingress origin configured as **`LEARNHUB_URL`**. The co-located runner usually uses `http://127.0.0.1`. |
| **PROD on EC2** | Use the current EC2 public address or the configured stable hostname. The workflow's PROD preflight logs the address it resolved for that deployment. |

- Open **`/`** for the frontend, **`/health/live`** for liveness, and **`/api/courses/catalog`** for the public catalog.
- Seeded DEV and Compose demo accounts use `instructor@learnhub.example.com` and `student@learnhub.example.com` with the configured demo password.

## Run locally with Docker Compose

1. Install Docker with Compose v2. Clone `mirakib/skillforge-lms` with your GitHub access. Run the commands below from the repository root in Bash or WSL.
2. Copy [`.env.example`](../.env.example) to **`.env`** on a fresh checkout. Set a separate strong value for each of the eight required secrets. Set **`JWT_SECRET`** to at least 32 bytes. Set **`DEMO_PASSWORD`** if you want demo accounts and the end-to-end smoke test.
3. Sign in to the DHI registry using your Docker credentials, then start the stack.

```bash
docker login dhi.io
docker compose up --build -d --wait
docker compose ps
curl -fsS http://localhost:8080/health/live  # Use LEARNHUB_PORT here if you changed it.
```

- Open **`http://localhost:8080`**, or use the port you set in **`LEARNHUB_PORT`**.
- With demo accounts seeded, run **`python3 tests/smoke.py`** from the repository root. It reads the demo password and port from `.env` or the shell and creates test records.
- Use **`docker compose stop`** to stop the local stack while keeping its data volumes.

## Configure GitHub variables and secrets

| Where to set it in GitHub | Type | Name | What to enter |
|---|---|---|---|
| **Settings → Secrets and variables → Actions** | Variable | **`AWS_ACCOUNT_ID`** | The 12-digit Academy AWS account ID for LearnHub ECR. |
| Repository Actions settings | Variable | **`AWS_REGION`** | **`ap-southeast-1`**. |
| Repository Actions settings | Variable | **`DHI_USERNAME`** | Docker account with access to the DHI images. |
| Repository Actions settings | Secret | **`DHI_TOKEN`** | Token that can pull from `dhi.io`. |
| Repository Actions settings | Secret | **`AWS_ECR_PUBLISH_ACCESS_KEY_ID`** | Access key ID for the existing LearnHub ECR publishing identity. |
| Repository Actions settings | Secret | **`AWS_ECR_PUBLISH_SECRET_ACCESS_KEY`** | Matching AWS secret access key. |
| **Settings → Environments → `dev`** | Variable | **`LEARNHUB_URL`** | DEV ingress origin as seen by the WSL runner, usually **`http://127.0.0.1`**. |
| Environment **`dev`** | Variable | **`LEARNHUB_ECR_AUTH_USER`** | Linux AWS operator user that runs the installed DEV ECR pull-password helper. |
| Environment **`dev`** | Secret | **`DEMO_PASSWORD`** | Password used when seeding the DEV demo accounts. Required by DEV workflow preflight. |
| **Settings → Environments → `production`** | Variable | **`PROD_INSTANCE_ID`** | Current LearnHub PROD EC2 instance ID. |
| Environment **`production`** | Variable | **`PROD_AWS_AUTH_USER`** | Linux AWS operator user on the PROD verification runner host, currently **`bjit`** on WSL. Needed for dynamic address lookup. |
| Environment **`production`** | Optional variable | **`LEARNHUB_URL`** | Stable DNS origin if you have one, for example `https://learnhub.example.com`. Leave blank for a dynamic EC2 address. |

- GitHub supplies **`GITHUB_TOKEN`** automatically. The workflow requests the permissions it needs for release tags, status updates, and the GitOps commits.
- Keep `.env`, AWS credentials, Kubernetes service account tokens, and SSH private keys out of Git. Enter values in the Secret settings where the table specifies **Secret**.
- Keep both GitHub environments scoped to **`main`**, and allow the workflow to update the release records on `main`. [GitHub environment settings](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

## One-time cluster and runner setup

| Component | Setup and check |
|---|---|
| **AWS PROD and ECR** | Provision the approved Singapore environment using the [Terraform instructions](../infra/terraform/run-instruction.md). Confirm the ECR repositories exist, the node is running, Traefik is reachable, and the K3s ECR credential provider is installed by node bootstrap. |
| **DEV K3s** | Use Ubuntu WSL with systemd, then run `sudo bash infra/dev/bootstrap-k3s.sh` from the checkout. Confirm `sudo k3s kubectl get nodes` shows a ready node. [DEV prerequisites](deployment.md#41-prepare-k3s-and-helm) |
| **Argo Git access** | Register separate read-only GitHub SSH deploy keys for DEV and PROD. Keep each private key on its administrator host. Argo connects to GitHub on SSH port 443. [GitHub SSH on HTTPS port](https://docs.github.com/en/authentication/troubleshooting-ssh/using-ssh-over-the-https-port) |
| **GitHub runner** | Follow the [WSL runner setup](deployment.md#55-wsl2-runner-setup-for-deployment-verification). In **Settings → Actions → Runners**, add the **`learnhub-prod-verify`** label to the WSL runner if it verifies PROD. The existing `learnhub-dev-wsl` runner carries both **`learnhub-dev`** and **`learnhub-prod-verify`** labels. The runner needs Git, curl, Python 3, and Kubernetes API access. |

### Prepare the workload Secrets

The ApplicationSet can sync as soon as it is installed if its environment already has a Git release record. On a fresh cluster, prepare its workload Secrets first.

| Environment | How to prepare the credentials |
|---|---|
| **DEV** | Fill a trusted, Git-ignored `.env` using [`.env.example`](../.env.example). Set `DEMO_PASSWORD` to the value you also store in the GitHub `dev` environment. Use the commands below to provision missing Secrets. [DEV Secret inventory](deployment.md#secrets) |
| **PROD** | On the AWS operator machine, run `python3 infra/prod/seed-parameters.py` to create missing Parameter Store entries. For HTTPS, supply both `--tls-certificate` and `--tls-private-key` for the configured hostname. Then run the PROD commands below on EC2. |

On fresh DEV WSL, run the following from the repository root. Existing Secrets are kept so their passwords continue matching the existing data.

```bash
(
  set -euo pipefail
  source ./.env
  sudo -v
  sudo k3s kubectl create namespace learnhub-dev --dry-run=client -o yaml \
    | sudo k3s kubectl apply -f -
  while read -r secret_name secret_key env_name; do
    existing=$(sudo k3s kubectl -n learnhub-dev get secret "$secret_name" --ignore-not-found -o name)
    [[ -z $existing ]] || continue
    printf '%s' "${!env_name:?Set this value in .env}" \
      | sudo k3s kubectl -n learnhub-dev create secret generic "$secret_name" \
          --from-file="$secret_key=/dev/stdin"
  done <<'LEARNHUB_SECRETS'
learnhub-auth jwt-secret JWT_SECRET
learnhub-postgres-admin password POSTGRES_ADMIN_PASSWORD
learnhub-users-db password USERS_DB_PASSWORD
learnhub-courses-db password COURSES_DB_PASSWORD
learnhub-enrollments-db password ENROLLMENTS_DB_PASSWORD
learnhub-mongo-admin password MONGO_ADMIN_PASSWORD
learnhub-notifications-db password NOTIFICATIONS_DB_PASSWORD
learnhub-broker password AMQP_PASSWORD
learnhub-demo password DEMO_PASSWORD
LEARNHUB_SECRETS
)
```

On PROD EC2, run this from the checkout after seeding Parameter Store.

```bash
sudo k3s kubectl create namespace learnhub-prod --dry-run=client -o yaml \
  | sudo k3s kubectl apply -f -
sudo python3 infra/prod/deploy.py --prepare-secrets
```

### Install Argo CD Core

Run the command for the current cluster from the repository checkout using its administrator access. Bootstrapping creates the namespace, installs Argo CD Core, and configures the ApplicationSet and verification roles.

```bash
# On DEV WSL
sudo bash infra/gitops/bootstrap.sh dev /path/to/dev-read-only-deploy-key
sudo k3s kubectl apply -f infra/dev/runner-access.yaml

# On PROD EC2
sudo bash infra/gitops/bootstrap.sh production /path/to/prod-read-only-deploy-key
```

| Cluster | App namespace | Argo records watched on `main` | Verification identity |
|---|---|---|---|
| DEV | `learnhub-dev` | `infra/gitops/releases/dev.json` | `learnhub-deploy` service account. Apply [DEV runner access](../infra/dev/runner-access.yaml) after bootstrap. |
| PROD | `learnhub-prod` | `infra/gitops/releases/production.json` | Scoped `learnhub-verify` service account created by bootstrap. |

| Starting point | Before the first deployment |
|---|---|
| Empty cluster | Dispatch the workflow to deploy the first verified release. That release becomes the recovery point for later deployments. |
| Fresh DEV cluster with an existing Git release record | Follow the [initial DEV ECR login](#initial-dev-ecr-login) so Argo can pull the images for its first sync. Later DEV preflights refresh the pull Secret. |
| Existing manual deployment | Record its verified live release in the environment's Git file before promotion. The record needs `deployment`, `chart_revision`, `release_tag`, and `values`. Match the live chart commit, eight `images`, bootstrap revision, ingress, and image-pull settings. Keep the `learnhub` release name, existing PVCs, and disabled automatic pruning during adoption. [ApplicationSet settings](../infra/gitops/applicationset.yaml) |
| 4 GiB node | Argo CD Core v3.6.6 runs four components with a combined **272 MiB** memory request and **864 MiB** memory limit. Check headroom with `sudo k3s kubectl top nodes` and `sudo k3s kubectl top pods -n argocd` before the first rollout. [Argo Core settings](../infra/gitops/core/kustomization.yaml) |

### Prepare the WSL verification runner

| Item | Setup |
|---|---|
| DEV kubeconfig | Use the `learnhub-deploy` service account and cluster CA. Place its kubeconfig at `~/.kube/learnhub-dev` under the runner account. |
| PROD kubeconfig | Use the `learnhub-verify` service account and cluster CA. Place its kubeconfig at `~/.kube/learnhub-prod` under the runner account. The current WSL setup points it to the private Kubernetes port forward on `https://127.0.0.1:16443`. |
| DEV ECR pull credentials | Install `infra/dev/ecr-pull-password.sh` as `/usr/local/sbin/learnhub-dev-ecr-password`, owned by root. Allow the runner to execute that command as the AWS operator named in **`LEARNHUB_ECR_AUTH_USER`**. The helper uses the existing operator role with a pull-only ECR session policy. |
| PROD EC2 address lookup | Install `infra/dev/prod-public-endpoint.sh` as `/usr/local/sbin/learnhub-prod-public-endpoint`, owned by root. Allow the runner to execute it as **`PROD_AWS_AUTH_USER`**, whose AWS identity needs `ec2:DescribeInstances`. |

Install the two helpers on the current WSL runner host.

```bash
sudo install -o root -g root -m 0755 infra/dev/ecr-pull-password.sh \
  /usr/local/sbin/learnhub-dev-ecr-password
sudo install -o root -g root -m 0755 infra/dev/prod-public-endpoint.sh \
  /usr/local/sbin/learnhub-prod-public-endpoint
```

Use `sudo visudo -f /etc/sudoers.d/learnhub-runner-helpers` to grant access to the two fixed commands. Adjust the run-as username if your AWS operator differs.

```sudoers
learnhub-runner ALL=(bjit) NOPASSWD: /usr/local/sbin/learnhub-dev-ecr-password "", /usr/local/sbin/learnhub-prod-public-endpoint ""
```

For the existing WSL service, `systemctl status learnhub-prod-kube-tunnel` checks the private API connection. To open the connection manually from the runner host, use the AWS CLI with the Session Manager plugin and keep the command running during verification. Set **`PROD_INSTANCE_ID`** in this shell to the value in the GitHub **`production`** environment. [AWS Session Manager port forwarding](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html#sessions-start-port-forwarding)

```bash
aws ssm start-session --region ap-southeast-1 --target "$PROD_INSTANCE_ID" \
  --document-name AWS-StartPortForwardingSession \
  --parameters '{"portNumber":["6443"],"localPortNumber":["16443"]}'
```

From the runner account, confirm the kubeconfigs work before dispatching a deployment.

```bash
k3s kubectl --kubeconfig ~/.kube/learnhub-dev -n argocd get applicationset learnhub-dev
k3s kubectl --kubeconfig ~/.kube/learnhub-prod -n argocd get applicationset learnhub-prod
```

### Initial DEV ECR login

On fresh DEV WSL with an existing Git release record, set up the runner's kubeconfig and helper, then create the ECR pull Secret once so Argo can pull the images recorded on `main`. As the runner user, set **`LEARNHUB_ECR_AUTH_USER`** and **`AWS_ACCOUNT_ID`** in the shell to the corresponding GitHub variable values, then run from the checkout.

```bash
export LEARNHUB_ECR_AUTH_USER
bash infra/dev/deploy-release.sh refresh-pull \
  "$AWS_ACCOUNT_ID.dkr.ecr.ap-southeast-1.amazonaws.com"
```
