locals {
  prod_backup_prefix     = "prod/*"
  backup_prefixes        = [local.prod_backup_prefix, "postgres/*", "mongodb/*"]
  prod_backup_object_arn = "${aws_s3_bucket.project["backups"].arn}/${local.prod_backup_prefix}"
  backup_upload_actions  = ["s3:PutObject", "s3:AbortMultipartUpload"]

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
    prod_backup_writer = {
      role    = aws_iam_role.node.arn
      actions = local.backup_upload_actions
      objects = [local.prod_backup_object_arn]
    }
    backup_reader = {
      role    = var.s3_job_roles.backup_reader
      actions = ["s3:GetObject", "s3:GetObjectVersion"]
      objects = [for prefix in local.backup_prefixes : "${aws_s3_bucket.project["backups"].arn}/${prefix}"]
    }
  }
}

data "aws_iam_policy_document" "s3_endpoint" {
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
        values   = local.backup_prefixes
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

  dynamic "statement" {
    for_each = var.enable_data_jobs ? [aws_s3_bucket.project["raw"].arn] : []

    content {
      actions   = ["s3:ListBucket"]
      resources = [statement.value]

      principals {
        type        = "*"
        identifiers = ["*"]
      }

      condition {
        test     = "ArnEquals"
        variable = "aws:PrincipalArn"
        values   = [aws_iam_role.data_job["enrollment-export"].arn]
      }

      condition {
        test     = "StringLike"
        variable = "s3:prefix"
        values   = ["enrollments/*"]
      }
    }
  }

  dynamic "statement" {
    for_each = local.data_jobs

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
        values   = [aws_iam_role.data_job[statement.key].arn]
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
