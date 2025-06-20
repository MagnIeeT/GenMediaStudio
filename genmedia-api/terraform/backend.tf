terraform {
  backend "gcs" {
    bucket = "pauldatta-terraform"
    prefix = "genmedia-api/state"
  }
}
