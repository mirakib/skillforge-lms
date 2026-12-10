terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      configuration_aliases = [aws.security_group_rules]
    }
  }
}

variable "prefix" { type = string }
variable "vpc_cidr" { type = string }
variable "subnet_cidr" { type = string }
variable "availability_zone" { type = string }
variable "https_cidrs" { type = set(string) }
variable "tags" { type = map(string) }

variable "http_cidrs" {
  type    = set(string)
  default = []
}

resource "aws_vpc" "this" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "${var.prefix}-vpc-main" }
}

resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.this.id
  cidr_block              = var.subnet_cidr
  availability_zone       = var.availability_zone
  map_public_ip_on_launch = false
  tags                    = { Name = "${var.prefix}-subnet-public-01" }
}

resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id
  tags   = { Name = "${var.prefix}-igw-public" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.this.id
  tags   = { Name = "${var.prefix}-rt-public" }
}

resource "aws_route" "internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.this.id
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

resource "aws_security_group" "node" {
  name        = "${var.prefix}-sg-app"
  description = "LearnHub HTTPS access and bootstrap egress"
  vpc_id      = aws_vpc.this.id
  tags        = { Name = "${var.prefix}-sg-app" }
}

resource "aws_vpc_security_group_ingress_rule" "http" {
  provider = aws.security_group_rules
  for_each = var.http_cidrs

  security_group_id = aws_security_group.node.id
  description       = "Approved LearnHub HTTP client"
  ip_protocol       = "tcp"
  from_port         = 80
  to_port           = 80
  cidr_ipv4         = each.key
}

resource "aws_vpc_security_group_ingress_rule" "https" {
  provider = aws.security_group_rules
  for_each = var.https_cidrs

  security_group_id = aws_security_group.node.id
  description       = "Approved LearnHub HTTPS client"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  cidr_ipv4         = each.key
}

resource "aws_vpc_security_group_egress_rule" "web" {
  provider = aws.security_group_rules
  for_each = { http = 80, https = 443 }

  security_group_id = aws_security_group.node.id
  description       = "OS package mirrors, AWS APIs and container registries"
  ip_protocol       = "tcp"
  from_port         = each.value
  to_port           = each.value
  cidr_ipv4         = "0.0.0.0/0"
}

locals {
  rule_ids = merge(
    { for name, rule in aws_vpc_security_group_egress_rule.web : "egress-${name}" => rule.id },
    { for cidr, rule in aws_vpc_security_group_ingress_rule.http : "ingress-http-${replace(replace(cidr, ".", "-"), "/", "-")}" => rule.id },
    { for cidr, rule in aws_vpc_security_group_ingress_rule.https : "ingress-${replace(replace(cidr, ".", "-"), "/", "-")}" => rule.id },
  )
  rule_tags = flatten([
    for name, id in local.rule_ids : [
      for key, value in merge(var.tags, { Name = "${var.prefix}-sgr-${name}" }) : {
        rule  = name
        id    = id
        key   = key
        value = value
      }
    ]
  ])
}

resource "aws_ec2_tag" "node_rule" {
  for_each = { for tag in local.rule_tags : "${tag.rule}:${tag.key}" => tag }

  resource_id = each.value.id
  key         = each.value.key
  value       = each.value.value
}

output "vpc_id" { value = aws_vpc.this.id }

output "public_subnet_id" {
  value      = aws_subnet.public.id
  depends_on = [aws_route.internet, aws_route_table_association.public]
}

output "public_route_table_id" { value = aws_route_table.public.id }

output "node_security_group_id" {
  value      = aws_security_group.node.id
  depends_on = [aws_ec2_tag.node_rule]
}
