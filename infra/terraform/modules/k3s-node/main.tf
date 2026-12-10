terraform {
  required_providers {
    aws = { source = "hashicorp/aws" }
  }
}

variable "name" { type = string }
variable "volume_name" { type = string }
variable "tags" { type = map(string) }
variable "ami_id" { type = string }
variable "root_volume_gib" { type = number }
variable "subnet_id" { type = string }
variable "security_group_id" { type = string }
variable "instance_profile_name" { type = string }
variable "bootstrap_config" { type = string }
variable "bootstrap_script" { type = string }
variable "deploy_script" { type = string }
variable "storage_class" { type = string }

data "aws_ami" "ubuntu" {
  owners = ["099720109477"]

  filter {
    name   = "image-id"
    values = [var.ami_id]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }

  filter {
    name   = "root-device-type"
    values = ["ebs"]
  }

  filter {
    name   = "name"
    values = ["ubuntu/images/*/ubuntu-noble-24.04-amd64-server-*"]
  }
}

locals {
  user_data = base64gzip(templatefile("${path.module}/cloud-init.yaml.tftpl", {
    bootstrap_config = base64encode(var.bootstrap_config)
    bootstrap_script = base64encode(var.bootstrap_script)
    deploy_script    = base64encode(var.deploy_script)
    storage_class    = base64encode(var.storage_class)
  }))
}

resource "aws_instance" "this" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = "t3a.medium"
  subnet_id                   = var.subnet_id
  vpc_security_group_ids      = [var.security_group_id]
  associate_public_ip_address = true
  iam_instance_profile        = var.instance_profile_name
  user_data_base64            = local.user_data

  # Updating user data does not make cloud-init replay first-boot scripts.
  user_data_replace_on_change = false

  credit_specification {
    cpu_credits = "standard"
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.root_volume_gib
    encrypted             = true
    delete_on_termination = true
  }

  tags        = { Name = var.name }
  volume_tags = merge(var.tags, { Name = var.volume_name })

  lifecycle {
    precondition {
      condition     = length(local.user_data) <= 21844
      error_message = "The compressed cloud-init payload must fit within EC2's 16 KiB raw user-data limit."
    }
  }
}

output "id" { value = aws_instance.this.id }
output "arn" { value = aws_instance.this.arn }
output "public_ip_at_refresh" { value = aws_instance.this.public_ip }
