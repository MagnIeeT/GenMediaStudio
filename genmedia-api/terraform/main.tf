terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 4.0.0"
    }
  }
}

provider "google" {
  project = var.project_id
}

data "google_project" "project" {}

resource "google_service_account" "github_actions_runner" {
  account_id   = var.service_account_id
  display_name = "GitHub Actions Runner"
}

resource "google_iam_workload_identity_pool" "github_pool" {
  workload_identity_pool_id = "github-actions-pool"
  display_name              = "GitHub Actions Pool"
}

resource "google_iam_workload_identity_pool_provider" "github_provider" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github_pool.workload_identity_pool_id
  workload_identity_pool_provider_id = "github-actions-provider"
  display_name                       = "GitHub Actions Provider"
  attribute_mapping = {
    "google.subject"       = "assertion.sub"
    "attribute.actor"      = "assertion.actor"
    "attribute.repository" = "assertion.repository"
  }
  attribute_condition = "attribute.repository == \"${var.github_repository}\""
  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account_iam_member" "github_actions_wi_user" {
  service_account_id = google_service_account.github_actions_runner.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github_pool.name}/attribute.repository/${var.github_repository}"
}

resource "google_project_iam_member" "vertex_ai_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = google_service_account.github_actions_runner.member
}

resource "google_project_iam_member" "storage_object_admin" {
  project = var.project_id
  role    = "roles/storage.objectAdmin"
  member  = google_service_account.github_actions_runner.member
}

resource "google_project_iam_member" "service_account_token_creator" {
  project = var.project_id
  role    = "roles/iam.serviceAccountTokenCreator"
  member  = google_service_account.github_actions_runner.member
}

resource "google_project_iam_member" "run_admin" {
  project = var.project_id
  role    = "roles/run.admin"
  member  = google_service_account.github_actions_runner.member
}

resource "google_service_account_iam_member" "cloudbuild_service_account_user" {
  service_account_id = "projects/${var.project_id}/serviceAccounts/${data.google_project.project.number}-compute@developer.gserviceaccount.com"
  role               = "roles/iam.serviceAccountUser"
  member             = google_service_account.github_actions_runner.member
}

resource "google_service_account_iam_member" "self_service_account_user" {
  service_account_id = google_service_account.github_actions_runner.name
  role               = "roles/iam.serviceAccountUser"
  member             = google_service_account.github_actions_runner.member
}

resource "google_project_iam_member" "artifact_registry_writer" {
  project = var.project_id
  role    = "roles/artifactregistry.writer"
  member  = google_service_account.github_actions_runner.member
}

resource "google_artifact_registry_repository" "genmedia_api_repo" {
  location      = "asia-southeast1"
  repository_id = "genmedia-api"
  description   = "Docker repository for GenMedia API"
  format        = "DOCKER"
}

resource "google_project_iam_member" "datastore_user" {
  project = var.project_id
  role    = "roles/datastore.user"
  member  = google_service_account.github_actions_runner.member
}

resource "google_project_iam_member" "service_account_user" {
  project = var.project_id
  role    = "roles/iam.serviceAccountUser"
  member  = google_service_account.github_actions_runner.member
}

resource "google_project_iam_member" "run_source_developer" {
  project = var.project_id
  role    = "roles/run.sourceDeveloper"
  member  = google_service_account.github_actions_runner.member
}
