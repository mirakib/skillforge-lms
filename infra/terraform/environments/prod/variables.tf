variable "aws_account_id" {
  type        = string
  description = "The assigned AWS account ID."

  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "Enter the assigned 12-digit AWS account ID."
  }
}

variable "aws_region" {
  type        = string
  default     = "ap-southeast-1"
  description = "The region assigned to this environment and its state bucket."
}

variable "network" {
  type = object({
    availability_zone = string
    vpc_cidr          = optional(string, "10.0.0.0/18")
    subnet_new_bits   = optional(number, 6)
    subnet_number     = optional(number, 0)
    web_ingress_cidrs = optional(set(string))
  })
  description = "VPC, public subnet and optional source ranges for TCP 80 and 443. Defaults carve out 10.0.0.0/24."

  validation {
    condition = (
      can(cidrnetmask(var.network.vpc_cidr)) &&
      can(cidrsubnet(var.network.vpc_cidr, var.network.subnet_new_bits, var.network.subnet_number))
    )
    error_message = "Supply a valid IPv4 CIDR and subnet bits/index contained within it."
  }

  validation {
    condition = alltrue([
      for cidr in coalesce(var.network.web_ingress_cidrs, toset([])) :
      can(cidrnetmask(cidr)) && !endswith(cidr, "/0")
    ])
    error_message = "Supply specific approved IPv4 CIDRs for web ingress."
  }
}

variable "ingress" {
  type = object({
    hostname       = string
    approved_cidrs = set(string)
  })
  default     = null
  description = "Approved TLS hostname and HTTPS source ranges used when network.web_ingress_cidrs is omitted."

  validation {
    condition = var.ingress == null ? true : (
      can(regex("^[a-z0-9]([a-z0-9.-]*[a-z0-9])?\\.[a-z][a-z0-9-]*$", var.ingress.hostname)) &&
      length(var.ingress.hostname) <= 253 && length(var.ingress.approved_cidrs) > 0 &&
      alltrue([for cidr in var.ingress.approved_cidrs : can(cidrnetmask(cidr)) && !endswith(cidr, "/0")])
    )
    error_message = "Configure a DNS hostname and explicit approved IPv4 CIDRs for HTTPS."
  }
}

variable "node" {
  type = object({
    ami_id                         = string
    root_volume_gib                = optional(number, 30)
    k3s_version                    = optional(string, "v1.37.3+k3s1")
    helm_version                   = optional(string, "v4.3.3")
    ecr_credential_provider_url    = string
    ecr_credential_provider_sha256 = string
  })
  description = "Approved amd64 Ubuntu AMI, gp3 budget and verified bootstrap artifact versions."

  validation {
    condition = (
      can(regex("^ami-[a-f0-9]{17}$", var.node.ami_id)) &&
      var.node.root_volume_gib >= 8 && var.node.root_volume_gib <= 30 && floor(var.node.root_volume_gib) == var.node.root_volume_gib &&
      can(regex("^v[0-9]+\\.[0-9]+\\.[0-9]+\\+k3s[0-9]+$", var.node.k3s_version)) &&
      can(regex("^v4\\.[0-9]+\\.[0-9]+$", var.node.helm_version)) &&
      can(regex("^https://[^[:space:]]+$", var.node.ecr_credential_provider_url)) &&
      can(regex("^[a-f0-9]{64}$", var.node.ecr_credential_provider_sha256))
    )
    error_message = "Supply an AMI ID, 8–30 GiB, pinned K3s and Helm versions, and a verified HTTPS ECR provider artifact and SHA-256."
  }
}

variable "operator_principal_arn" {
  type        = string
  description = "Your assigned IAM user or an approved operator role that can assume the LearnHub operator role."

  validation {
    condition     = can(regex("^arn:aws:iam::${var.aws_account_id}:(user|role)/[^*?]+$", var.operator_principal_arn))
    error_message = "Use a concrete IAM user or role ARN in the assigned account."
  }
}

variable "create_deployment_document" {
  type        = bool
  default     = false
  nullable    = false
  description = "Enable the custom SSM Run Command path after Academy approval for document management and version-specific S3 reads. The default uses Session Manager."
}

variable "github" {
  type = object({
    oidc_provider_arn      = string
    repository             = string
    publish_branch         = optional(string, "main")
    production_environment = optional(string, "production")
  })
  default     = null
  description = "An approved, existing GitHub OIDC provider and the exact private repository."

  validation {
    condition = var.github == null ? true : (
      can(regex("^arn:aws:iam::${var.aws_account_id}:oidc-provider/token\\.actions\\.githubusercontent\\.com$", var.github.oidc_provider_arn)) &&
      can(regex("^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", var.github.repository)) &&
      can(regex("^[A-Za-z0-9_./-]+$", var.github.publish_branch)) &&
      can(regex("^[A-Za-z0-9_.-]+$", var.github.production_environment))
    )
    error_message = "Supply an exact GitHub provider ARN, owner/repository, publish branch and deployment environment."
  }
}

variable "schedule" {
  type = object({
    enabled        = optional(bool, true)
    timezone       = optional(string, "Asia/Dhaka")
    utc_offset     = optional(string, "+06:00")
    start_hour     = optional(number, 9)
    stop_hour      = optional(number, 17)
    excluded_dates = optional(set(string), ["2026-12-16", "2026-12-25"])
  })
  default     = {}
  description = "Workday hours and holiday exclusions in the project's fixed-offset timezone."

  validation {
    condition = (
      var.schedule.start_hour >= 0 && var.schedule.stop_hour <= 23 &&
      var.schedule.start_hour < var.schedule.stop_hour &&
      floor(var.schedule.start_hour) == var.schedule.start_hour && floor(var.schedule.stop_hour) == var.schedule.stop_hour &&
      can(timeadd("2026-01-01T00:00:00${var.schedule.utc_offset}", "0s")) &&
      alltrue([for day in var.schedule.excluded_dates :
        can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", day)) && can(timeadd("${day}T00:00:00Z", "0s"))
      ])
    )
    error_message = "Supply whole hours in ascending order, an RFC3339 timezone offset and valid YYYY-MM-DD exclusions."
  }
}

variable "s3_job_roles" {
  type = object({
    raw_writer    = optional(string)
    backup_writer = optional(string)
    backup_reader = optional(string)
  })
  default     = {}
  description = "Optional approved job roles. Their IAM policies must also allow the designated S3 operations."

  validation {
    condition = alltrue([for arn in values(var.s3_job_roles) :
      arn == null ? true : can(regex("^arn:aws:iam::${var.aws_account_id}:role/[^*?]+$", arn))
    ])
    error_message = "Use concrete IAM role ARNs for S3 jobs."
  }
}
