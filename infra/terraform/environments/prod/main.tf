locals {
  prefix             = module.naming.prefix
  parameter_prefix   = module.naming.parameter_prefix
  partition          = data.aws_partition.current.partition
  account_region_arn = "arn:${local.partition}:ssm:${var.aws_region}:${var.aws_account_id}"
  boundary_arn       = "arn:${local.partition}:iam::${var.aws_account_id}:policy/BJIT-ACADEMY-YSD6-DEVOPS-CLOUD-TRAINEES-BOUNDARY"
  node_name          = "${local.prefix}-ec2-app-01"
}

module "network" {
  source = "../../modules/network"

  providers = {
    aws                      = aws
    aws.security_group_rules = aws.security_group_rules
  }

  prefix            = local.prefix
  vpc_cidr          = var.network.vpc_cidr
  subnet_cidr       = cidrsubnet(var.network.vpc_cidr, var.network.subnet_new_bits, var.network.subnet_number)
  availability_zone = var.network.availability_zone
  http_cidrs        = coalesce(var.network.web_ingress_cidrs, toset([]))
  https_cidrs       = coalesce(var.network.web_ingress_cidrs, var.ingress == null ? toset([]) : var.ingress.approved_cidrs)
}

# Resolve the AMI independently of policy updates that must precede node creation.
data "aws_ami" "ubuntu" {
  owners = ["099720109477"]

  filter {
    name   = "image-id"
    values = [var.node.ami_id]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }

  filter {
    name   = "root-device-type"
    values = ["ebs"]
  }

  filter {
    name   = "name"
    values = ["ubuntu/images/*/ubuntu-noble-24.04-amd64-server-*"]
  }
}

module "node" {
  source = "../../modules/k3s-node"

  name                  = local.node_name
  volume_name           = "${local.prefix}-ebs-root-01"
  tags                  = module.naming.tags
  ami_id                = data.aws_ami.ubuntu.id
  root_volume_gib       = var.node.root_volume_gib
  subnet_id             = module.network.public_subnet_id
  security_group_id     = module.network.node_security_group_id
  instance_profile_name = aws_iam_instance_profile.node.name

  bootstrap_config = jsonencode({
    region                         = var.aws_region
    node_name                      = local.node_name
    k3s_version                    = var.node.k3s_version
    helm_version                   = var.node.helm_version
    ecr_credential_provider_url    = var.node.ecr_credential_provider_url
    ecr_credential_provider_sha256 = var.node.ecr_credential_provider_sha256
    registry_host                  = local.ecr_registry
    deployment_parameter           = aws_ssm_parameter.deployment.name
  })
  bootstrap_script = file("${path.module}/../../../prod/bootstrap.sh")
  deploy_script    = file("${path.module}/../../../prod/deploy.py")
  storage_class    = file("${path.module}/../../../helm/learnhub-local-retain.yaml")

  depends_on = [aws_iam_role_policy.node, aws_iam_role_policy_attachment.ssm_agent, aws_vpc_endpoint.s3]
}
