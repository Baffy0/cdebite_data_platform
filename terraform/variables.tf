
variable "aws_region" {
  description = "AWS region for the CDEBite data lake"
  type        = string
  default     = "eu-north-1"
}

variable "bucket_name" {
  description = "Globally unique name for the CDEBite data lake"
  type        = string
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}
