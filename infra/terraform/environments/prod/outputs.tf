output "instance_id" {
  value = module.node.id
}

output "instance_public_ip_at_refresh" {
  description = "An observed address, which may change after EC2 stop/start."
  value       = module.node.public_ip_at_refresh
}

output "ecr_repository_urls" {
  value = { for name, repository in aws_ecr_repository.service : name => repository.repository_url }
}

output "deployment_parameter" {
  value = aws_ssm_parameter.deployment.name
}

output "deployment_document" {
  value = one(aws_ssm_document.deploy[*].name)
}

output "deployment_log_group" {
  value = aws_cloudwatch_log_group.deployment.name
}

output "release_bucket" {
  value = aws_s3_bucket.project["releases"].bucket
}

output "operator_role_arn" {
  value = aws_iam_role.operator.arn
}

output "github_role_arns" {
  value = { for key, role in aws_iam_role.github : key => role.arn }
}
