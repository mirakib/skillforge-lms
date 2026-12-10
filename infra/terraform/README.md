# LearnHub AWS PROD provisioning

Terraform provisions the LearnHub network, private ECR repositories, S3 buckets, and one `t3a.medium` K3s node in Singapore (`ap-southeast-1`). Cloud-init installs K3s, Helm, AWS CLI, and the ECR credential provider, starts the SSM Agent, and prepares the `learnhub-prod` namespace and retaining storage class. [Redmine #660777](https://redmine.bjitgroup.com/issues/660777)

Use the assigned Academy AWS identity, approved network access, and Terraform 1.10 or later. Keep local `.tfvars`, state, saved plans, and backend config outside Git. The PowerShell commands below run from the repository root.

## Bootstrap the state bucket

For a new environment, copy [the bootstrap example](bootstrap/bootstrap.tfvars.example) to `infra/terraform/bootstrap/bootstrap.tfvars` and set the assigned account and region. Review the plan before applying it. For an existing environment, reuse its bootstrap state and `state_bucket` output.

```powershell
terraform -chdir=infra/terraform/bootstrap init
terraform -chdir=infra/terraform/bootstrap plan -var-file=bootstrap.tfvars -out=bootstrap.tfplan
terraform -chdir=infra/terraform/bootstrap apply bootstrap.tfplan
$stateBucket = terraform -chdir=infra/terraform/bootstrap output -raw state_bucket
```

## Provision PROD

Copy [the PROD example](environments/prod/prod.tfvars.example) to `infra/terraform/environments/prod/prod.tfvars`. Set the assigned account and IAM principal, a Canonical Ubuntu 24.04 AMD64 AMI in Singapore, and an Availability Zone that offers `t3a.medium`. Set the ECR credential provider URL to the verified Linux AMD64 executable and enter its SHA-256. The bootstrap requires approved outbound HTTP and HTTPS for package and artifact downloads and AWS APIs.

Set `create_deployment_document = false` when installing LearnHub through Session Manager. Keep `ingress` unset for initial node verification. Add an approved hostname, TLS parameters, and approved client CIDRs when enabling HTTPS ingress.

```powershell
$stateBucket = terraform -chdir=infra/terraform/bootstrap output -raw state_bucket
terraform -chdir=infra/terraform/environments/prod init "-backend-config=backend.hcl.example" "-backend-config=bucket=$stateBucket"
terraform -chdir=infra/terraform/environments/prod plan -var-file=prod.tfvars -out=prod.tfplan
```

Review the plan for the assigned region, project ownership tags, and the single EC2 instance. Apply the reviewed plan and read the outputs.

```powershell
terraform -chdir=infra/terraform/environments/prod apply prod.tfplan
terraform -chdir=infra/terraform/environments/prod output
```

## Verify the instance

Wait for the EC2 health checks and Systems Manager registration. Open a Session Manager shell using the Academy identity authorized for the instance and run:

```bash
sudo cloud-init status --wait
sudo k3s kubectl get nodes
sudo k3s kubectl get namespace learnhub-prod
sudo k3s kubectl get storageclass learnhub-local-retain
```

Expect cloud-init to report `done` and K3s to show the node as `Ready`. Record the apply summary, EC2 health, SSM status, ownership tags, and workday scheduler configuration with the provisioning ticket. Continue with the [LearnHub deployment guide](../../docs/deployment.md#prod-deployment) when the tested images and application secrets are ready.
