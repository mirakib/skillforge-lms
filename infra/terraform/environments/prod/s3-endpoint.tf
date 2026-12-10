locals {
  s3_job_access = {
    raw_writer = {
      role    = var.s3_job_roles.raw_writer
      actions = ["s3:PutObject"]
      objects = ["${aws_s3_bucket.project["raw"].arn}/enrollments/*"]
    }
    backup_writer = {
      role    = var.s3_job_roles.backup_writer
      actions = ["s3:PutObject"]
      objects = ["${aws_s3_bucket.project["backups"].arn}/postgres/*", "${aws_s3_bucket.project["backups"].arn}/mongodb/*"]
    }
    backup_reader = {
      role    = var.s3_job_roles.backup_reader
      actions = ["s3:GetObject", "s3:GetObjectVersion"]
      objects = ["${aws_s3_bucket.project["backups"].arn}/postgres/*", "${aws_s3_bucket.project["backups"].arn}/mongodb/*"]
    }
  }
}

data "aws_iam_policy_document" "s3_endpoint" {
  statement {
    sid       = "ReadVersionedReleaseBundles"
    actions   = ["s3:GetObjectVersion"]
    resources = ["${aws_s3_bucket.project["releases"].arn}/releases/*"]

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    condition {
      test     = "ArnEquals"
      variable = "aws:PrincipalArn"
      values   = [aws_iam_role.node.arn]
    }
  }

  statement {
    sid       = "DownloadECRImageLayers"
    actions   = ["s3:GetObject"]
    resources = ["arn:${local.partition}:s3:::prod-${var.aws_region}-starport-layer-bucket/*"]

    principals {
      type        = "*"
      identifiers = ["*"]
    }
  }

  statement {
    sid     = "ReadRegionalSSMAgentArtifacts"
    actions = ["s3:GetObject"]
    resources = [
      "arn:${local.partition}:s3:::amazon-ssm-${var.aws_region}/*",
      "arn:${local.partition}:s3:::aws-ssm-${var.aws_region}/*",
    ]

    principals {
      type        = "*"
      identifiers = ["*"]
    }
  }

  dynamic "statement" {
    for_each = var.s3_job_roles.backup_reader == null ? [] : [var.s3_job_roles.backup_reader]

    content {
      sid       = "ListBackupPrefixesForRestore"
      actions   = ["s3:ListBucket"]
      resources = [aws_s3_bucket.project["backups"].arn]

      principals {
        type        = "*"
        identifiers = ["*"]
      }

      condition {
        test     = "ArnEquals"
        variable = "aws:PrincipalArn"
        values   = [statement.value]
      }

      condition {
        test     = "StringLike"
        variable = "s3:prefix"
        values   = ["postgres/*", "mongodb/*"]
      }
    }
  }

  dynamic "statement" {
    for_each = { for key, access in local.s3_job_access : key => access if access.role != null }

    content {
      actions   = statement.value.actions
      resources = statement.value.objects

      principals {
        type        = "*"
        identifiers = ["*"]
      }

      condition {
        test     = "ArnEquals"
        variable = "aws:PrincipalArn"
        values   = [statement.value.role]
      }
    }
  }
}

resource "aws_vpc_endpoint" "s3" {
  vpc_id            = module.network.vpc_id
  service_name      = "com.amazonaws.${var.aws_region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [module.network.public_route_table_id]
  policy            = data.aws_iam_policy_document.s3_endpoint.json
  tags              = { Name = "${local.prefix}-vpce-s3" }
}
