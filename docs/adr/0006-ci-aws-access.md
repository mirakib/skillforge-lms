# ADR-0006 · CI access to AWS

**14 December 2026 · Revised 24 December 2026 · Implemented delivery path**

| Identity | Current use |
| --- | --- |
| GitHub Actions publisher | Publishes tested images to private ECR using the configured AWS publishing credentials in GitHub Actions secrets. The release manifest records the ECR digests. |
| DEV self-hosted WSL2 runner | Checks DEV through scoped Kubernetes credentials. The ECR helper uses the local operator identity to obtain a pull-only session and refresh the `learnhub-ecr-pull` registry Secret. |
| PROD verification runner | Reads the current EC2 public address using `PROD_INSTANCE_ID` and the configured read-only AWS helper. Reaches the private K3s API through the AWS-managed Session Manager port-forwarding document and uses scoped Kubernetes credentials to verify the release. Update both the tunnel target and `PROD_INSTANCE_ID` after instance replacement. |
| PROD node and operator | The EC2 instance role supplies the K3s ECR credential provider and reads the allowed deployment configuration and application parameters. The operator uses Session Manager for administration and documented manual maintenance. |
| Argo CD Core | Reconciles the chart in each cluster, using read access to the repository and the relevant cluster and namespace permissions. GitHub Actions commits the environment release record and verifies the resulting sync. |

**Decision.** Keep publishing, image pulls, runner verification, and host administration separate. Use the existing ECR publishing identity and GitOps for automated promotion. Session Manager supports the verification connection and operator access. The December 11 deployment used manual Helm through a session. Checkpoint 3 verified the Argo CD path. [Release workflow](../../.github/workflows/pipeline.yml) · [Manual deployment #660779](https://redmine.bjitgroup.com/issues/660779) · [Promotion #660798](https://redmine.bjitgroup.com/issues/660798)

**Alternatives and follow-up.** An approved GitHub OIDC role could replace the publishing keys with short-lived AWS STS credentials. Terraform has optional trust configuration for this path. Adoption requires Academy approval for the trusted provider and role, and workflow changes to request the token and assume that role. The active workflow uses neither GitHub OIDC nor a custom SSM document. The audit identified that the current Academy publisher identity has broader permissions than ECR publishing requires. Moving to an approved ECR-only identity is a tracked permission improvement. PROD backup/export job roles follow [ADR-0013](0013-prod-data-job-credentials-and-s3-gateway.md). [Terraform IAM](../../infra/terraform/environments/prod/iam.tf) · [ADR-0008](0008-argo-core-promotion-and-rollback.md)

**Implementation** · [DEV pull helper](../../infra/dev/ecr-pull-password.sh) · [DEV runner permissions](../../infra/dev/runner-access.yaml) · [PROD node bootstrap](../../infra/prod/bootstrap.sh) · [Deployment guide](../deployment.md#prod-deployment)
