# ADR-0003 · Single-node K3s for DEV and PROD

**7 December 2026 · Proposed deployment design · Review pending**

- **Context and problem.** Handbook §4 items 1–3 require code-built local DEV and AWS PROD on Kubernetes. The AWS allocation permits one production instance.
- **Options.** Compose provides the local baseline. A multi-node Kubernetes design exceeds the production instance allocation. K3s fits Kubernetes onto the permitted single node in each environment.
- **Proposed decision.** Build a local K3s DEV VM and one K3s AWS PROD node from versioned inputs. Provision AWS resources using Terraform and deploy common workloads with environment-specific settings and storage.
- **Consequences.** DEV and PROD use the same orchestrator and can share deployment definitions. One PROD node remains a shared failure domain. Rollouts require measured capacity, and host failures depend on a rebuild and restore procedure.
- **Traceability.** Handbook §4 items 1–4 and 6 · BR-06, BR-07 and BR-09. [Checkpoint 2 WBS](../02-wbs.md#week-2--build-reproducible-k3s-environments-for-local-dev-and-aws-prod)

## DEV bootstrap for W2-S1-T2

Use a dedicated systemd-based Linux VM on a private VM network with outbound HTTPS. The VM definition should include Bash and curl, then invoke `sudo bash infra/dev/bootstrap-k3s.sh` from the repository root in the guest. The bootstrap pins the K3s release and its installer and uses the built-in single-server SQLite datastore. [Bootstrap script](../../infra/dev/bootstrap-k3s.sh) · [Redmine #660773](https://redmine.bjitgroup.com/issues/660773)

Keep the generated admin kubeconfig root-only and enable Kubernetes Secret encryption at rest. Disable the bundled Traefik and ServiceLB components so the host bootstrap leaves application ingress to the workload definitions. Capture the bootstrap output and the single `Ready` node for the ticket. Keep the kubeconfig and node token on the VM.

## Workload packaging

One [Helm chart](../../infra/helm/learnhub/Chart.yaml) defines the shared workload resources. DEV values select local containerd images and `local-path` storage. PROD values select approved registry references and a retaining storage class. Provision namespaces, Secrets, and the PROD StorageClass outside the release lifecycle. Keep the StatefulSet and claim-template names stable when adopting existing data. [Deployment and migration guide](../deployment.md)
