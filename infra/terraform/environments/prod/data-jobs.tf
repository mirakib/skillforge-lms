variable "enable_data_jobs" {
  type        = bool
  default     = false
  description = "Provision the PROD job image repository and scoped AWS roles for the Kubernetes data jobs."
}

locals {
  databricks_token_parameter = "${local.parameter_prefix}/databricks-token"
  databricks_token_arn       = "${local.account_region_arn}:parameter${local.databricks_token_parameter}"
  data_jobs = var.enable_data_jobs ? {
    enrollment-export = {
      actions = ["s3:GetObject", "s3:PutObject"]
      objects = ["${aws_s3_bucket.project["raw"].arn}/enrollments/*"]
    }
    database-backup = {
      actions = local.backup_upload_actions
      objects = [local.prod_backup_object_arn]
    }
  } : {}
}

resource "aws_ecr_repository" "data_jobs" {
  count = var.enable_data_jobs ? 1 : 0

  name                 = "${local.prefix}-ecr-data-jobs"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = true

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = { Name = "${local.prefix}-ecr-data-jobs" }
}

data "aws_iam_policy_document" "data_job_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "AWS"
      identifiers = [aws_iam_role.node.arn]
    }
  }
}

data "aws_iam_policy_document" "data_job" {
  for_each = local.data_jobs

  statement {
    actions   = each.value.actions
    resources = each.value.objects
  }

  dynamic "statement" {
    for_each = each.key == "enrollment-export" ? [local.databricks_token_arn] : []

    content {
      actions   = ["ssm:GetParameter"]
      resources = [statement.value]
    }
  }

  dynamic "statement" {
    for_each = each.key == "enrollment-export" ? [aws_s3_bucket.project["raw"].arn] : []

    content {
      actions   = ["s3:ListBucket"]
      resources = [statement.value]

      condition {
        test     = "StringLike"
        variable = "s3:prefix"
        values   = ["enrollments/*"]
      }
    }
  }
}

resource "aws_iam_role" "data_job" {
  for_each = local.data_jobs

  name                 = "${local.prefix}-role-${each.key}"
  assume_role_policy   = data.aws_iam_policy_document.data_job_trust.json
  permissions_boundary = local.boundary_arn
  tags                 = { Name = "${local.prefix}-role-${each.key}" }
}

resource "aws_iam_role_policy" "data_job" {
  for_each = aws_iam_role.data_job

  name   = "${local.prefix}-policy-${each.key}"
  role   = each.value.name
  policy = data.aws_iam_policy_document.data_job[each.key].json
}

output "data_job_role_arns" {
  value = { for name, role in aws_iam_role.data_job : name => role.arn }
}

output "data_job_repository_url" {
  value = one(aws_ecr_repository.data_jobs[*].repository_url)
}
