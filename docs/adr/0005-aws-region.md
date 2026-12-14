# ADR-0005 · AWS Singapore region for PROD

**14 December 2026 · Implemented in Terraform**

| Aspect | Summary |
| --- | --- |
| **Decision** | Use AWS Asia Pacific (Singapore), `ap-southeast-1`, for LearnHub PROD. Configure the Terraform S3 backend, EC2, ECR, Parameter Store, project buckets, and the workday schedules in that region. Keep the schedule timezone set to `Asia/Dhaka`. |
| **Rationale** | The Academy requires one AWS region. Singapore is the region selected in the project plan and used for the verified PROD provisioning. This supports one regional inventory, one set of release references and a repeatable rebuild. |
| **Alternative** | A different region would require a new check of Academy access and instance availability, plus new region-specific release and state configuration. |
| **Trade-offs** | The single-node, single-region setup has no regional failover. A region change requires coordinated updates to the Terraform backend, PROD inputs, ECR references and DEV pull configuration. |

**Traceability** · [Project plan](../03-project-plan.md) · [PROD provisioning #660777](https://redmine.bjitgroup.com/issues/660777) · [PROD inputs](../../infra/terraform/environments/prod/prod.tfvars.example) · [S3 backend example](../../infra/terraform/environments/prod/backend.hcl.example)
