# ADR-0003 · Single-node K3s for DEV and PROD

**7 December 2026 · Updated 14 December 2026 · Implemented in DEV and PROD**

| Aspect | Summary |
| --- | --- |
| **Decision** | Use one K3s node per environment and one Helm chart for five application Deployments, three stateful backing services and a PostgreSQL bootstrap Job. Run DEV in local Ubuntu WSL2 with Traefik and ServiceLB. Provision PROD on one `t3a.medium` EC2 instance in Singapore with Terraform and cloud-init. Administer the PROD node through Session Manager. |
| **Constraint** | Both environments must be provisioned from code and run Kubernetes. The AWS allocation permits one instance. |
| **Alternatives** | Docker Compose serves as the local baseline. Multi-node Kubernetes exceeds the AWS allocation. |
| **Trade-offs** | The same workload definitions and image digests can run in both environments. Each node is a single failure domain. The PROD local volumes live on the node's EBS-backed storage, so recovery from storage loss requires backup and restore. Rollouts depend on measured headroom. |

The December 11 release verified the same eight ECR digests in both environments. PROD evidence records all five Deployments and three StatefulSets Ready, three PVCs Bound, and a passing learner smoke test. [DEV release run](https://github.com/mirakib/skillforge-lms/actions/runs/48725464350) · [PROD deployment #660779](https://redmine.bjitgroup.com/issues/660779) · [PROD smoke #660781](https://redmine.bjitgroup.com/issues/660781)

**Traceability** · Handbook §4 items 1–4 and 6 · BR-06, BR-07, BR-09 · [DEV bootstrap](../../infra/dev/bootstrap-k3s.sh) · [Shared Helm chart](../../infra/helm/learnhub/Chart.yaml) · [Terraform runbook](../../infra/terraform/run-instruction.md) · [PROD deployment guide](../deployment.md#prod-deployment)
