
resource "google_storage_bucket" "genmedia_bucket" {
  force_destroy               = false
  location                    = "ASIA-SOUTHEAST1"
  name                        = "genmedia-bucket"
  project                     = "alchemy-463304"
  public_access_prevention    = "inherited"
  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
}

# This is a adk agent specific bucket
resource "google_storage_bucket" "pauldatta_agents" {
  force_destroy               = false
  location                    = "US"
  name                        = "pauldatta-agents"
  project                     = "alchemy-463304"
  public_access_prevention    = "enforced"
  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
}
