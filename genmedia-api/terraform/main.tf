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

resource "google_artifact_registry_repository" "genmedia_api_repo" {
  location      = "asia-southeast1"
  repository_id = "genmedia-api"
  description   = "Docker repository for GenMedia API"
  format        = "DOCKER"
}

resource "google_artifact_registry_repository" "genstudio_frontend_repo" {
  location      = "asia-southeast1"
  repository_id = "genstudio-frontend"
  description   = "Docker repository for GenStudio Frontend"
  format        = "DOCKER"
}
