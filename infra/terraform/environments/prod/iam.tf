data "aws_iam_policy_document" "ec2_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "node" {
  name                 = "${local.prefix}-role-node"
  assume_role_policy   = data.aws_iam_policy_document.ec2_trust.json
  permissions_boundary = local.boundary_arn
  tags                 = { Name = "${local.prefix}-role-node" }
}

resource "aws_iam_instance_profile" "node" {
  name = "${local.prefix}-profile-node"
  role = aws_iam_role.node.name
  tags = { Name = "${local.prefix}-profile-node" }
}

resource "aws_iam_role_policy_attachment" "ssm_agent" {
  role       = aws_iam_role.node.name
  policy_arn = "arn:${local.partition}:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

data "aws_iam_policy_document" "node" {
  statement {
    sid       = "ECRRegistryAuthentication"
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }

  statement {
    sid       = "PullLearnHubImages"
    actions   = ["ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"]
    resources = [for repository in aws_ecr_repository.service : repository.arn]
  }

  statement {
    sid       = "ReadPinnedReleaseObjects"
    actions   = ["s3:GetObjectVersion"]
    resources = ["${aws_s3_bucket.project["releases"].arn}/releases/*"]
  }

  statement {
    sid       = "UploadProductionBackups"
    actions   = local.backup_upload_actions
    resources = [local.prod_backup_object_arn]
  }

  statement {
    sid       = "ReadDeploymentConfiguration"
    actions   = ["ssm:GetParameter", "ssm:GetParameters"]
    resources = concat([aws_ssm_parameter.deployment.arn], local.secret_parameter_arns)
  }

  # The SSM managed policy includes account-wide parameter reads. Restrict those calls here.
  statement {
    sid           = "DenyUnrelatedParameters"
    effect        = "Deny"
    actions       = ["ssm:GetParameter", "ssm:GetParameters", "ssm:GetParameterHistory"]
    not_resources = concat([aws_ssm_parameter.deployment.arn], local.secret_parameter_arns)
  }

  statement {
    sid       = "DenyRecursiveParameterReads"
    effect    = "Deny"
    actions   = ["ssm:GetParametersByPath"]
    resources = ["*"]
  }

  statement {
    sid       = "DiscoverCloudWatchLogGroup"
    actions   = ["logs:DescribeLogGroups"]
    resources = ["*"]
  }

  statement {
    sid     = "WriteDeploymentLogs"
    actions = ["logs:CreateLogStream", "logs:DescribeLogStreams", "logs:PutLogEvents"]
    resources = [
      trimsuffix(aws_cloudwatch_log_group.deployment.arn, ":*"),
      "${trimsuffix(aws_cloudwatch_log_group.deployment.arn, ":*")}:log-stream:*",
    ]
  }
}

resource "aws_iam_role_policy" "node" {
  name   = "${local.prefix}-policy-node"
  role   = aws_iam_role.node.name
  policy = data.aws_iam_policy_document.node.json
}

data "aws_iam_policy_document" "operator_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "AWS"
      identifiers = [var.operator_principal_arn]
    }
  }
}

resource "aws_iam_role" "operator" {
  name                 = "${local.prefix}-role-operator"
  assume_role_policy   = data.aws_iam_policy_document.operator_trust.json
  permissions_boundary = local.boundary_arn
  tags                 = { Name = "${local.prefix}-role-operator" }
}

data "aws_iam_policy_document" "deploy" {
  count = var.create_deployment_document ? 1 : 0

  statement {
    sid       = "RunOnlyLearnHubDeploymentDocument"
    actions   = ["ssm:SendCommand"]
    resources = [module.node.arn, aws_ssm_document.deploy[0].arn]
  }

  statement {
    sid       = "ReadCommandInvocationStatus"
    actions   = ["ssm:GetCommandInvocation"]
    resources = ["*"]
  }

  statement {
    sid       = "CheckManagedNodeReachability"
    actions   = ["ssm:DescribeInstanceInformation"]
    resources = ["*"]
  }

  statement {
    sid       = "ReadLearnHubDeploymentDocument"
    actions   = ["ssm:DescribeDocument"]
    resources = [aws_ssm_document.deploy[0].arn]
  }
}

data "aws_iam_policy_document" "publish" {
  statement {
    sid       = "ECRRegistryAuthentication"
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }

  statement {
    sid = "PublishLearnHubImages"
    actions = [
      "ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:CompleteLayerUpload",
      "ecr:DescribeImages", "ecr:DescribeImageScanFindings", "ecr:GetDownloadUrlForLayer", "ecr:InitiateLayerUpload", "ecr:PutImage", "ecr:UploadLayerPart",
    ]
    resources = [for repository in aws_ecr_repository.service : repository.arn]
  }

  statement {
    sid       = "PublishReleaseBundles"
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.project["releases"].arn}/releases/*"]
  }
}

data "aws_iam_policy_document" "operator" {
  source_policy_documents = concat(data.aws_iam_policy_document.deploy[*].json, [data.aws_iam_policy_document.publish.json])

  statement {
    sid     = "StartLearnHubSession"
    actions = ["ssm:StartSession"]
    resources = [
      module.node.arn,
      "${local.account_region_arn}:document/SSM-SessionManagerRunShell",
      "arn:${local.partition}:ssm:${var.aws_region}::document/SSM-SessionManagerRunShell",
    ]
  }

  statement {
    sid       = "ManageOwnSessions"
    actions   = ["ssmmessages:OpenDataChannel", "ssm:ResumeSession", "ssm:TerminateSession"]
    resources = ["${local.account_region_arn}:session/*"]

    condition {
      test     = "StringEquals"
      variable = "ssm:resourceTag/aws:ssmmessages:session-id"
      values   = ["&{aws:userid}"]
    }
  }

  statement {
    sid       = "SeedLearnHubParameters"
    actions   = ["ssm:AddTagsToResource", "ssm:PutParameter"]
    resources = local.secret_parameter_arns
  }

  statement {
    sid       = "ReadDeploymentConfiguration"
    actions   = ["ssm:GetParameter"]
    resources = [aws_ssm_parameter.deployment.arn]
  }

  statement {
    sid       = "DiscoverOwnNode"
    actions   = ["ec2:DescribeInstances", "ssm:DescribeInstanceInformation"]
    resources = ["*"]
  }
}

resource "aws_iam_role_policy" "operator" {
  name   = "${local.prefix}-policy-operator"
  role   = aws_iam_role.operator.name
  policy = data.aws_iam_policy_document.operator.json
}

locals {
  github_subjects = var.github == null ? {} : merge(
    { publish = "repo:${var.github.repository}:ref:refs/heads/${var.github.publish_branch}" },
    var.create_deployment_document ? { deploy = "repo:${var.github.repository}:environment:${var.github.production_environment}" } : {},
  )
}

data "aws_iam_policy_document" "github_trust" {
  for_each = local.github_subjects

  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [var.github.oidc_provider_arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values   = [each.value]
    }
  }
}

resource "aws_iam_role" "github" {
  for_each = local.github_subjects

  name                 = "${local.prefix}-role-ci-${each.key}"
  assume_role_policy   = data.aws_iam_policy_document.github_trust[each.key].json
  permissions_boundary = local.boundary_arn
  tags                 = { Name = "${local.prefix}-role-ci-${each.key}" }
}

resource "aws_iam_role_policy" "github" {
  for_each = aws_iam_role.github

  name   = "${local.prefix}-policy-ci-${each.key}"
  role   = each.value.name
  policy = each.key == "publish" ? data.aws_iam_policy_document.publish.json : data.aws_iam_policy_document.deploy[0].json
}
