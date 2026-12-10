locals {
  ecr_registry = "${var.aws_account_id}.dkr.ecr.${var.aws_region}.${data.aws_partition.current.dns_suffix}"
  image_names  = toset(["frontend", "users", "courses", "enrollments", "notifications", "postgres", "mongodb", "rabbitmq"])
}

resource "aws_ecr_repository" "service" {
  for_each = local.image_names

  name                 = "${local.prefix}-ecr-${each.key}"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = { Name = "${local.prefix}-ecr-${each.key}" }
}
