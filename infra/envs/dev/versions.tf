terraform {
  # Upper bound: the last release published before 2026-12-05 (HCSEC-2026-64).
  required_version = ">= 1.5, <= 1.17.3"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "7.46.1"
    }
  }

  # The template selects the backend type but leaves the globally unique bucket to
  # each engagement: pass it with `terraform init -backend-config=...`.
  backend "gcs" {}
}

provider "google" {
  project = var.project_id
  region  = var.region
}
