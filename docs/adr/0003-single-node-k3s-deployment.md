# ADR-0003 · Single-node K3s for DEV and PROD

**7 December 2026 · DEV verified 9 December · PROD design pending review**

| Aspect | Summary |
| --- | --- |
| **Decision** | Use one K3s node per environment and one Helm chart with environment-specific settings and storage. Use bundled Traefik and ServiceLB for DEV browser access. Provision the planned AWS node with Terraform. |
| **Constraint** | Both environments must be provisioned from code and run Kubernetes. The AWS allocation permits one instance. |
| **Alternatives** | Docker Compose serves as the local baseline. Multi-node Kubernetes exceeds the AWS allocation. |
| **Trade-offs** | DEV and PROD share deployment definitions. Rollouts depend on measured headroom. A PROD node failure requires rebuild and restore. |

**Traceability** · Handbook §4 items 1–4 and 6 · BR-06, BR-07, BR-09 · [DEV verification](../02-wbs.md#w2-s1-t4--deploy-learnhub-to-dev-and-run-the-application-smoke-workflow) · [Deployment guide](../deployment.md) · [DEV bootstrap ticket #660773](https://redmine.bjitgroup.com/issues/660773)

**Implementation** · [K3s bootstrap](../../infra/dev/bootstrap-k3s.sh) · [Shared Helm chart](../../infra/helm/learnhub/Chart.yaml)
