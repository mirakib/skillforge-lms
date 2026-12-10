variable "trainee_id" {
  type    = string
  default = "30255"
}

locals {
  owner   = "trainee-${var.trainee_id}"
  project = "learnhub"
}

output "prefix" {
  value = "${local.owner}-${local.project}"
}

output "parameter_prefix" {
  value = "/${local.owner}/${local.project}"
}

output "tags" {
  value = {
    Owner       = local.owner
    Project     = local.project
    Environment = "prod"
    CostCenter  = "bjit-academy-ysd6-devops-cloud-final-project"
  }
}
