variable "aws_region" {
  description = "Primary AWS region for S3 bucket (EU/Germany DSGVO alignment)."
  type        = string
  default     = "eu-central-1"
}

variable "domain_name" {
  description = "Subdomain served via CloudFront."
  type        = string
  default     = "consult.by-adrian.de"
}

variable "bucket_name" {
  description = "Globally unique S3 bucket name for static site assets."
  type        = string
  default     = "consult-by-adrian-de-static"
}

variable "enable_custom_domain" {
  description = "Set true AFTER creating the ACM DNS validation CNAME at your DNS provider."
  type        = bool
  default     = false
}

variable "create_github_oidc_provider" {
  description = "Set true only if token.actions.githubusercontent.com OIDC provider does not yet exist in this AWS account."
  type        = bool
  default     = false
}

variable "github_repo" {
  description = "GitHub repository allowed to assume the deploy role via OIDC."
  type        = string
  default     = "ami-1337/consult-page"
}
