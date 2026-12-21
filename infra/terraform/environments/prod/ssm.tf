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
    secrets      = local.secret_parameter_names
    ingress_host = var.ingress == null ? null : var.ingress.hostname
  })
  tags = { Name = "${local.prefix}-param-deployment" }
}

resource "aws_cloudwatch_log_group" "deployment" {
  name              = "${local.parameter_prefix}/deployment"
  retention_in_days = 7
  tags              = { Name = "${local.prefix}-logs-deployment" }
}
