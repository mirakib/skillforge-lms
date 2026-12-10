locals {
  application_parameters = {
    jwt_secret                = "app/jwt-secret"
    postgres_admin_password   = "app/postgres-admin-password"
    users_db_password         = "app/users-db-password"
    courses_db_password       = "app/courses-db-password"
    enrollments_db_password   = "app/enrollments-db-password"
    mongo_admin_password      = "app/mongo-admin-password"
    notifications_db_password = "app/notifications-db-password"
    amqp_password             = "app/amqp-password"
  }
  tls_parameters = var.ingress == null ? tomap({}) : tomap({
    tls_certificate = "tls/certificate"
    tls_private_key = "tls/private-key"
  })
  secret_parameter_names = {
    for key, suffix in merge(local.application_parameters, local.tls_parameters) : key => "${local.parameter_prefix}/${suffix}"
  }
  secret_parameter_arns = [for name in values(local.secret_parameter_names) : "${local.account_region_arn}:parameter${name}"]
}

resource "aws_ssm_parameter" "deployment" {
  name        = "${local.parameter_prefix}/deployment/config"
  type        = "String"
  description = "Nonsecret LearnHub PROD deployment configuration"
  value = jsonencode({
    release_bucket = aws_s3_bucket.project["releases"].bucket
    image_repos    = { for name, repository in aws_ecr_repository.service : name => repository.repository_url }
    secrets        = local.secret_parameter_names
    ingress_host   = var.ingress == null ? null : var.ingress.hostname
  })
  tags = { Name = "${local.prefix}-param-deployment" }
}

moved {
  from = aws_ssm_document.deploy
  to   = aws_ssm_document.deploy[0]
}

resource "aws_ssm_document" "deploy" {
  count = var.create_deployment_document ? 1 : 0

  name            = "${local.prefix}-ssm-deploy"
  document_format = "JSON"
  document_type   = "Command"
  target_type     = "/AWS::EC2::Instance"

  content = jsonencode({
    schemaVersion = "2.2"
    description   = "Deploy an approved, versioned LearnHub release bundle"
    parameters = {
      ReleaseKey = {
        type              = "String"
        allowedPattern    = "^releases/[a-f0-9]{40}/learnhub\\.tar\\.gz$"
        interpolationType = "ENV_VAR"
      }
      VersionId = {
        type              = "String"
        allowedPattern    = "^[-A-Za-z0-9._+/=]{1,1024}$"
        interpolationType = "ENV_VAR"
      }
      BundleSha256 = {
        type              = "String"
        allowedPattern    = "^[a-f0-9]{64}$"
        interpolationType = "ENV_VAR"
      }
    }
    mainSteps = [{
      name   = "DeployLearnHub"
      action = "aws:runShellScript"
      inputs = {
        timeoutSeconds = "1800"
        runCommand = [
          "set -eu",
          "exec /usr/local/sbin/learnhub-deploy \"$SSM_ReleaseKey\" \"$SSM_VersionId\" \"$SSM_BundleSha256\"",
        ]
      }
    }]
  })

  tags = { Name = "${local.prefix}-ssm-deploy" }
}

resource "aws_cloudwatch_log_group" "deployment" {
  name              = "${local.parameter_prefix}/deployment"
  retention_in_days = 7
  tags              = { Name = "${local.prefix}-logs-deployment" }
}
