output "workload_identity_provider" {
  description = "The full identifier of the Workload Identity Provider."
  value       = google_iam_workload_identity_pool_provider.github_provider.name
}

output "service_account_email" {
  description = "The email address of the created service account."
  value       = google_service_account.github_actions_runner.email
}

output "artifact_registry_repository_url" {
  description = "The URL of the Artifact Registry repository."
  value       = "${google_artifact_registry_repository.genmedia_api_repo.location}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.genmedia_api_repo.repository_id}"
}
