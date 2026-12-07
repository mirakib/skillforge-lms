# ADR-0003 · Single-node K3s for DEV and PROD

**7 December 2026 · Proposed deployment design · Review pending**

- **Context and problem.** Handbook §4 items 1–3 require code-built local DEV and AWS PROD on Kubernetes. The AWS allocation permits one production instance.
- **Options.** Compose provides the local baseline. A multi-node Kubernetes design exceeds the production instance allocation. K3s fits Kubernetes onto the permitted single node in each environment.
- **Proposed decision.** Build a local K3s DEV VM and one K3s AWS PROD node from versioned inputs. Provision AWS resources using Terraform and deploy common workloads with environment-specific settings and storage.
- **Consequences.** DEV and PROD use the same orchestrator and can share deployment definitions. One PROD node remains a shared failure domain. Rollouts require measured capacity, and host failures depend on a rebuild and restore procedure.
- **Traceability.** Handbook §4 items 1–4 and 6 · BR-06, BR-07 and BR-09. [Checkpoint 2 WBS](../02-wbs.md#week-2--build-reproducible-k3s-environments-for-local-dev-and-aws-prod)
