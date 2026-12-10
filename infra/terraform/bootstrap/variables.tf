variable "aws_account_id" {
  type        = string
  description = "The AWS account assigned by the Academy."

  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "Enter the assigned 12-digit AWS account ID."
  }
}

variable "aws_region" {
  type        = string
  default     = "ap-southeast-1"
  description = "The assigned AWS region, which must match the PROD backend configuration."
}

variable "state_bucket_suffix" {
  type        = string
  default     = ""
  description = "An optional numeric suffix if the standard, globally unique bucket name is taken."

  validation {
    condition     = can(regex("^(-[0-9]{2})?$", var.state_bucket_suffix))
    error_message = "Use an empty suffix or a suffix such as -01."
  }
}
