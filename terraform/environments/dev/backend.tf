terraform {
  backend "gcs" {
    bucket = "storepulse-dev-tfstate-515079128787"
    prefix = "storepulse/dev"
  }
}
