locals {
  project_buckets = {
    releases = "${local.prefix}-s3-releases"
    raw      = "${local.prefix}-s3-data-raw"
    backups  = "${local.prefix}-s3-backup"
  }
}

resource "aws_s3_bucket" "project" {
  for_each = local.project_buckets

  bucket        = each.value
  force_destroy = true
  tags          = { Name = each.value }
}

resource "aws_s3_bucket_public_access_block" "project" {
  for_each = aws_s3_bucket.project

  bucket                  = each.value.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "project" {
  for_each = aws_s3_bucket.project

  bucket = each.value.id

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_versioning" "project" {
  # Run Command retrieves the release bundle by its S3 object version ID.
  for_each = var.create_deployment_document ? toset(["releases"]) : toset([])

  bucket = aws_s3_bucket.project[each.key].id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "project" {
  for_each = aws_s3_bucket.project

  bucket = each.value.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

data "aws_iam_policy_document" "bucket_transport" {
  for_each = aws_s3_bucket.project

  statement {
    sid       = "DenyInsecureTransport"
    effect    = "Deny"
    actions   = ["s3:*"]
    resources = [each.value.arn, "${each.value.arn}/*"]

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }

  dynamic "statement" {
    for_each = each.key == "backups" ? [aws_vpc_endpoint.s3.id] : []

    content {
      sid       = "DenyProductionBackupUploadsOutsideGateway"
      effect    = "Deny"
      actions   = ["s3:PutObject"]
      resources = [local.prod_backup_object_arn]

      principals {
        type        = "*"
        identifiers = ["*"]
      }

      condition {
        test     = "StringNotEquals"
        variable = "aws:SourceVpce"
        values   = [statement.value]
      }
    }
  }
}

resource "aws_s3_bucket_policy" "project" {
  for_each = aws_s3_bucket.project

  bucket     = each.value.id
  policy     = data.aws_iam_policy_document.bucket_transport[each.key].json
  depends_on = [aws_s3_bucket_public_access_block.project]
}
