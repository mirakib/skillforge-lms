# Deploy LearnHub with Argo CD Core

**LearnHub CI and ECR Publishing** builds and tags selected images as `sha-<commit-SHA>`. After ECR verification the deployment jobs commit the eight digest-pinned Helm image values to the selected environment's file. Its Argo CD Core ApplicationSet watches that file and renders the chart from the exact source commit recorded in `release.json`. A chart or image change reaches PROD only when the PROD record is updated after DEV verification.

## Prepare each cluster

1. Confirm K3s, Traefik, the environment's namespace, application Secrets, and persistent storage are available. Keep the existing PVCs and application namespace. On PROD, run `sudo python3 infra/prod/deploy.py --prepare-secrets` from the checkout to populate application Secrets from Parameter Store after the namespace exists. Confirm the EC2 instance is running and the K3s ECR credential provider can pull the LearnHub images. [Existing K3s and application setup](deployment.md)
2. Create a separate read-only GitHub SSH deploy key for each cluster. Keep the private key on its cluster administrator's host and register the public half with the private repository. The bootstrap connects to GitHub SSH on port 443 to use the PROD security group's existing web egress. Run it from the repository checkout with an administrator kubeconfig for that cluster. [GitHub SSH on port 443](https://docs.github.com/en/authentication/troubleshooting-ssh/using-ssh-over-the-https-port)

   ```bash
   bash infra/gitops/bootstrap.sh dev /path/to/dev-read-only-deploy-key
   bash infra/gitops/bootstrap.sh production /path/to/prod-read-only-deploy-key
   ```

   Run only the command for the current cluster. The bootstrap installs Argo CD Core v3.6.6 and its repository connection. Its four long-running containers request 272 MiB combined and have 864 MiB of combined memory limits. Check `kubectl top nodes` and `kubectl top pods -n argocd` before allowing a rollout on a 4 GiB node.
3. Use the existing `learnhub-dev` runner label for DEV. Register a trusted Linux runner with label `learnhub-prod-verify` that can reach the PROD Kubernetes API privately. The release build and Git commits use GitHub-hosted runners. Give the verification runner the scoped `learnhub-verify` service account from the bootstrap. For DEV, keep its existing `learnhub-deploy` kubeconfig and ECR pull-password helper. Set `KUBECONFIG` in the runner service environment or place it at `~/.kube/learnhub-dev` or `~/.kube/learnhub-prod` on the corresponding runner.
4. Set `LEARNHUB_URL` in the GitHub `dev` environment to the DEV ingress origin. The WSL runner can use `http://127.0.0.1` when it shares the K3s host. DEV also uses `LEARNHUB_ECR_AUTH_USER` and the `DEMO_PASSWORD` secret.
5. For the scheduled PROD instance with a dynamic address, keep `PROD_INSTANCE_ID` in the GitHub `production` environment and set `PROD_AWS_AUTH_USER` to the runner host's AWS operator account. The operator needs `ec2:DescribeInstances`. An administrator installs the [address lookup helper](../infra/dev/prod-public-endpoint.sh) outside the runner checkout and grants the runner access to that fixed command. On the LearnHub WSL host, the runner user is `learnhub-runner` and the AWS operator is `bjit`.

   ```bash
   sudo install -o root -g root -m 0755 infra/dev/prod-public-endpoint.sh \
     /usr/local/sbin/learnhub-prod-public-endpoint
   sudo visudo -f /etc/sudoers.d/learnhub-prod-public-endpoint
   ```

   ```sudoers
   learnhub-runner ALL=(bjit) NOPASSWD: /usr/local/sbin/learnhub-prod-public-endpoint ""
   ```

   PROD preflight resolves the current public IPv4 address for `PROD_INSTANCE_ID` and passes the URL through to the UI, liveness, and catalog checks, including rollback verification. A stable DNS hostname can be set as `LEARNHUB_URL` in the `production` environment. For an initial PROD HTTPS deployment, provision `learnhub-tls` for that hostname in `learnhub-prod`.

## Run the workflow

Open [LearnHub CI and ECR Publishing](https://github.com/mirakib/skillforge-lms/actions/workflows/pipeline.yml) and select **Run workflow** on `main` as the repository owner. Use the existing build and scan inputs, and select **Deployment After Release Verification**.

| Choice | Result |
|---|---|
| `publish-only` | Default. Verifies and saves the ECR release. Automatic push runs use this behavior. |
| `dev` | Commits the DEV Helm values, waits for Argo CD, and runs the DEV smoke test. |
| `dev-and-prod` | Runs DEV first and promotes the same digest set to PROD after DEV passes. |
| `rehearse-dev-rollback` | Requires a healthy DEV baseline and a different candidate. After the new rollout and smoke test pass, the job intentionally fails to exercise rollback and recovery verification. The overall run shows the intentional failure. |

On an empty cluster, the first verified deployment becomes its recovery point. For a cluster with an existing manual deployment, first record its verified image digests, chart commit, and Helm overrides under `infra/gitops/releases/dev.json` or `infra/gitops/releases/production.json` and verify Argo adopts the same live resources. The files contain `deployment`, `chart_revision`, `release_tag`, and `values`. `values` includes the eight `images`, `bootstrap.revision`, environment ingress settings, and image pull settings. Use the existing release name `learnhub` and keep automatic pruning disabled during adoption. The workflow stops if it sees existing workloads without a Git recovery point.

## Automatic recovery

For an update, preflight confirms that the previously committed release is healthy and passes smoke checks. The rollout then verifies the intended deployment, chart SHA, all eight workload images, and ready replicas. If the verification job fails, a GitHub-hosted job restores the previous file only if the failed candidate is still current. Argo CD reconciles the new Git commit and a follow-up job verifies the recovered release. For a first install with no recovery point, fix the reported issue before attempting another release. Restore procedures change Kubernetes desired state. Database changes and persistent data require their own recovery procedure.

Before enabling routine PROD promotion, complete a DEV deployment and a successful rollback rehearsal. Confirm **Verify Recovery and Run Smoke Tests** is green after the intentional failure. A PROD verification runner is required to confirm the rollout and recovery from GitHub Actions.
