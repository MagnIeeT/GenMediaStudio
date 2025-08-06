variable "project_id" {
  description = "The GCP project ID."
  type        = string
}

variable "service_account_id" {
  description = "The desired ID for the new service account."
  type        = string
  default     = "github-actions-runner"
}

variable "github_repository" {
  description = "Your GitHub repository in the format 'owner/repo'."
  type        = string
}

variable "gemini_api_key" {
  description = "The API key for the Gemini API."
  type        = string
  sensitive   = true
}
