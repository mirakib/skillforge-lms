# ADR-0006 · CI access to AWS

**14 December 2026 · Checkpoint 2 implementation and planned OIDC migration**

| Identity | Checkpoint 2 use |
| --- | --- |
| GitHub Actions publisher | Publishes tested images to private ECR using the configured AWS publishing credentials in GitHub Actions secrets. The release manifest records the ECR digests. |
| DEV self-hosted WSL2 runner | Deploys through a namespace-scoped Kubernetes service account. An AWS CLI helper runs under the configured local operator account, assumes a pull-only session for the LearnHub ECR repositories, and writes the registry token to the `learnhub-ecr-pull` Kubernetes Secret. |
| PROD operator and node | The operator uses Session Manager to install the DEV-verified release. The EC2 instance role supplies scoped credentials to the K3s ECR credential provider and reads the LearnHub deployment configuration and application parameters. |

**Decision.** Keep image publishing, DEV image pulls, and PROD operator and node access separate. The GitHub workflow ends at ECR verification. Terraform defaults to manual Session Manager for PROD. The December 11 deployment used that path. [Release workflow](../../.github/workflows/pipeline.yml) · [PROD deployment #660779](https://redmine.bjitgroup.com/issues/660779)

**Planned migration.** Exchange a GitHub OIDC identity token for short-lived AWS STS credentials. Bind the publishing role to the repository and release branch. Use a separate production-environment role for automated deployment once the deployment method and permissions are approved. Terraform supports trust configuration for the Academy account's approved OIDC provider. The workflow still needs to request the GitHub token and assume the appropriate role. [Terraform IAM](../../infra/terraform/environments/prod/iam.tf) · [PROD promotion task #660798](https://redmine.bjitgroup.com/issues/660798)

**Implementation** · [DEV pull helper](../../infra/dev/ecr-pull-password.sh) · [DEV runner permissions](../../infra/dev/runner-access.yaml) · [PROD node bootstrap](../../infra/prod/bootstrap.sh) · [Deployment guide](../deployment.md#prod-deployment)
