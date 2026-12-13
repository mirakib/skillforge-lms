module "naming" {
  source = "../../modules/naming"
}

provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.aws_account_id]

  default_tags {
    tags = module.naming.tags
  }
}

# The Academy policy checks the parent security group's Owner tag.
# Use this alias for rules so they are created without the provider's default tags.
provider "aws" {
  alias               = "security_group_rules"
  region              = var.aws_region
  allowed_account_ids = [var.aws_account_id]

  ignore_tags {
    keys = concat(keys(module.naming.tags), ["Name"])
  }
}

data "aws_partition" "current" {}
