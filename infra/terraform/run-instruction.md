Run these from the repository root in PowerShell with AWS credentials configured. First, confirm you’re in the Academy account ending in 0408.

For GitHub Actions inputs, Argo CD setup, and application verification after provisioning, use the [LearnHub workflow runbook](../../docs/argo-deployment.md). For a complete rebuild with the PROD backup and reporting jobs, set `enable_data_jobs = true` in the approved `prod.tfvars` and follow the [Operations Runbook](../../docs/06-runbook.md#enable-the-two-prod-cronjobs). The flag defaults to `false`; the in-cluster jobs also require the node credential broker and project data-job setup.

```powershell
aws sts get-caller-identity --query Account --output text
```

### 1. Bootstrap the S3 state bucket

```powershell
terraform "-chdir=infra/terraform/bootstrap" init
```
```powershell
terraform "-chdir=infra/terraform/bootstrap" plan "-var-file=bootstrap.tfvars" "-out=bootstrap.tfplan"
```

Review the plan, then apply it and capture the bucket name.

```powershell
terraform "-chdir=infra/terraform/bootstrap" apply "bootstrap.tfplan"
```
```powershell
$stateBucket = terraform "-chdir=infra/terraform/bootstrap" output -raw state_bucket
```

### 2. Provision PROD

In the same PowerShell session, initialize the PROD backend and create the plan.

```powershell
terraform "-chdir=infra/terraform/environments/prod" init `
  "-backend-config=backend.hcl" `
  "-backend-config=bucket=$stateBucket"
```
```powershell
terraform "-chdir=infra/terraform/environments/prod" plan "-var-file=prod.tfvars" "-out=prod.tfplan"
```

Review the PROD plan, then apply it.

```powershell
terraform "-chdir=infra/terraform/environments/prod" apply "prod.tfplan"
```
```powershell
terraform "-chdir=infra/terraform/environments/prod" output
```

### 3. Tear down PROD

Use the same AWS account, PROD backend, and input files used for provisioning. The force-delete settings remove the contents of the disposable S3 buckets and ECR repositories. If you enabled those settings after provisioning, apply a reviewed normal plan first so Terraform records them in state.

Create and review the destroy plan before applying it. [Terraform destroy planning](https://developer.hashicorp.com/terraform/cli/commands/plan#planning-modes)

```powershell
terraform "-chdir=infra/terraform/environments/prod" plan -destroy "-var-file=prod.tfvars" "-out=prod-destroy.tfplan"
```

```powershell
terraform "-chdir=infra/terraform/environments/prod" apply "prod-destroy.tfplan"
terraform "-chdir=infra/terraform/environments/prod" state list
```

Confirm the apply succeeded and the PROD state list is empty before continuing. If you ran the Parameter Store seed helper, review its separately managed parameters as part of the cleanup.

### 4. Tear down bootstrap

Use the original bootstrap local state. This step deletes the S3 backend and any state history it contains.

```powershell
terraform "-chdir=infra/terraform/bootstrap" plan -destroy "-var-file=bootstrap.tfvars" "-out=bootstrap-destroy.tfplan"
```

Review the bootstrap destroy plan, then apply it and confirm the bootstrap state list is empty.

```powershell
terraform "-chdir=infra/terraform/bootstrap" apply "bootstrap-destroy.tfplan"
terraform "-chdir=infra/terraform/bootstrap" state list
```
