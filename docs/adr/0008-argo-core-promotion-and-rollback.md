# ADR-0008 · Argo CD Core promotion and rollback

**18 December 2026 · Revised 24 December 2026 · DEV and PROD recovery paths exercised**

| Aspect | Summary |
| --- | --- |
| **Context** | DEV runs in WSL2 and PROD shares a single 4 GB EC2 node with application workloads and databases. Both clusters need a repeatable release path within the Academy access constraints. |
| **Options** | Apply Helm directly from an operator session, push changes from GitHub through a remote deployment document, or have lightweight in-cluster controllers reconcile reviewed Git release records. |
| **Decision** | Use Argo CD Core in both environments. Keep the chart revision, PostgreSQL bootstrap revision, and digest-pinned Helm values in each environment's Git release record. The ApplicationSet watches the two release records on `main` at a 45-second interval; each generated Application renders the shared Helm chart at its recorded chart revision. Argo syncs it with self-healing enabled and automatic pruning disabled. |
| **Promotion** | The repository owner dispatches `dev-and-prod` on `main`. Preflight records the previous healthy release, DEV reconciles and passes verification, then PROD consumes the same verified digest set. The private API connection uses the verification runner. PROD preflight resolves the current public address from `PROD_INSTANCE_ID` for ingress checks. Update that variable after instance replacement. |
| **Rollback** | When verification fails after promotion, the workflow restores the previous release record while the failed candidate is still current. Argo reconciles the restored state, then the workflow verifies recovery. First deployments lack a previous release, and database recovery has its own procedure. If PROD rolls back after DEV passes, the two environments can temporarily run different releases. |
| **Consequences** | Git provides a record of promoted and restored state. Reconciliation depends on Git, registry access, and reachable verification runners. One node per environment remains a shared failure domain. |

**Evidence** · [Promotion #660798](https://redmine.bjitgroup.com/issues/660798) · [Matching DEV and PROD release](https://github.com/mirakib/skillforge-lms/actions/runs/49560838609) · [Release rollback #660799](https://redmine.bjitgroup.com/issues/660799) · [PROD controlled readiness rollback, 21 Dec](https://github.com/mirakib/skillforge-lms/actions/runs/50766050981) · [ApplicationSet](../../infra/gitops/applicationset.yaml) · [Deployment workflow](../../.github/workflows/deploy.yml)
