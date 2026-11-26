# __generated__ by Terraform
# Please review these resources and move them into your main configuration files.

# __generated__ by Terraform
resource "google_bigquery_dataset" "storepulse_raw_expanded" {
  dataset_id                      = "storepulse_raw_expanded"
  default_partition_expiration_ms = 0
  delete_contents_on_destroy      = false
  description                     = null
  friendly_name                   = null
  is_case_insensitive             = false
  labels                          = {}
  location                        = "asia-south1"
  max_time_travel_hours           = "168"
  project                         = "storepulse-dev"
  resource_tags                   = {}
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = "projectOwners"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = null
    user_by_email  = "admin@avinashx.altostrat.com"
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "READER"
    special_group  = "projectReaders"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "WRITER"
    special_group  = "projectWriters"
    user_by_email  = null
  }
}

# __generated__ by Terraform
resource "google_bigquery_dataset" "storepulse_staging" {
  dataset_id                      = "storepulse_staging"
  default_partition_expiration_ms = 0
  delete_contents_on_destroy      = false
  description                     = null
  friendly_name                   = null
  is_case_insensitive             = false
  labels                          = {}
  location                        = "asia-south1"
  max_time_travel_hours           = "168"
  project                         = "storepulse-dev"
  resource_tags                   = {}
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = "projectOwners"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = null
    user_by_email  = "admin@avinashx.altostrat.com"
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "READER"
    special_group  = "projectReaders"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "WRITER"
    special_group  = "projectWriters"
    user_by_email  = null
  }
}

# __generated__ by Terraform
resource "google_bigquery_dataset" "storepulse_analytics" {
  dataset_id                      = "storepulse_analytics"
  default_partition_expiration_ms = 0
  delete_contents_on_destroy      = false
  description                     = null
  friendly_name                   = null
  is_case_insensitive             = false
  labels                          = {}
  location                        = "asia-south1"
  max_time_travel_hours           = "168"
  project                         = "storepulse-dev"
  resource_tags                   = {}
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = "projectOwners"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = null
    user_by_email  = "admin@avinashx.altostrat.com"
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "READER"
    special_group  = "projectReaders"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "WRITER"
    special_group  = "projectWriters"
    user_by_email  = null
  }
}

# __generated__ by Terraform
resource "google_bigquery_dataset" "storepulse_curated_expanded" {
  dataset_id                      = "storepulse_curated_expanded"
  default_partition_expiration_ms = 0
  delete_contents_on_destroy      = false
  description                     = null
  friendly_name                   = null
  is_case_insensitive             = false
  labels                          = {}
  location                        = "asia-south1"
  max_time_travel_hours           = "168"
  project                         = "storepulse-dev"
  resource_tags                   = {}
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = "projectOwners"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = null
    user_by_email  = "admin@avinashx.altostrat.com"
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "READER"
    special_group  = "projectReaders"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "READER"
    special_group  = null
    user_by_email  = "storepulse-runtime@storepulse-dev.iam.gserviceaccount.com"
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "WRITER"
    special_group  = "projectWriters"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "WRITER"
    special_group  = null
    user_by_email  = "storepulse-runtime@storepulse-dev.iam.gserviceaccount.com"
  }
}

# __generated__ by Terraform
resource "google_bigquery_dataset" "storepulse_raw" {
  dataset_id                      = "storepulse_raw"
  default_partition_expiration_ms = 0
  delete_contents_on_destroy      = false
  description                     = null
  friendly_name                   = null
  is_case_insensitive             = false
  labels                          = {}
  location                        = "asia-south1"
  max_time_travel_hours           = "168"
  project                         = "storepulse-dev"
  resource_tags                   = {}
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = "projectOwners"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = null
    user_by_email  = "admin@avinashx.altostrat.com"
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "READER"
    special_group  = "projectReaders"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "WRITER"
    special_group  = "projectWriters"
    user_by_email  = null
  }
}

# __generated__ by Terraform
resource "google_bigquery_dataset" "storepulse_curated" {
  dataset_id                      = "storepulse_curated"
  default_partition_expiration_ms = 0
  delete_contents_on_destroy      = false
  description                     = null
  friendly_name                   = null
  is_case_insensitive             = false
  labels                          = {}
  location                        = "asia-south1"
  max_time_travel_hours           = "168"
  project                         = "storepulse-dev"
  resource_tags                   = {}
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = "projectOwners"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "OWNER"
    special_group  = null
    user_by_email  = "admin@avinashx.altostrat.com"
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "READER"
    special_group  = "projectReaders"
    user_by_email  = null
  }
  access {
    domain         = null
    group_by_email = null
    iam_member     = null
    role           = "WRITER"
    special_group  = "projectWriters"
    user_by_email  = null
  }
}

# __generated__ by Terraform from "projects/storepulse-dev/locations/asia-south1/services/storepulse-dashboard"
resource "google_cloud_run_v2_service" "dashboard" {
  annotations          = {}
  client               = "gcloud"
  client_version       = "592.0.0"
  custom_audiences     = []
  deletion_protection  = true
  description          = null
  ingress              = "INGRESS_TRAFFIC_ALL"
  invoker_iam_disabled = false
  labels               = {}
  launch_stage         = "GA"
  location             = "asia-south1"
  name                 = "storepulse-dashboard"
  project              = "storepulse-dev"
  scaling {
    manual_instance_count = 0
    min_instance_count    = 0
    scaling_mode          = null
  }
  template {
    annotations                      = {}
    encryption_key                   = null
    execution_environment            = null
    gpu_zonal_redundancy_disabled    = false
    labels                           = {}
    max_instance_request_concurrency = 160
    revision                         = null
    service_account                  = "storepulse-runtime@storepulse-dev.iam.gserviceaccount.com"
    session_affinity                 = false
    timeout                          = "300s"
    containers {
      args           = []
      base_image_uri = null
      command        = []
      depends_on     = []
      image          = "asia-south1-docker.pkg.dev/storepulse-dev/storepulse-repo/storepulse-dashboard:v1"
      name           = null
      working_dir    = null
      env {
        name  = "BQ_LOCATION"
        value = "asia-south1"
      }
      env {
        name  = "GCP_PROJECT"
        value = "storepulse-dev"
      }
      ports {
        container_port = 8080
        name           = "http1"
      }
      resources {
        cpu_idle = true
        limits = {
          cpu    = "2"
          memory = "2Gi"
        }
        startup_cpu_boost = true
      }
      startup_probe {
        failure_threshold     = 1
        initial_delay_seconds = 0
        period_seconds        = 240
        timeout_seconds       = 240
        tcp_socket {
          port = 8080
        }
      }
    }
  }
  traffic {
    percent  = 100
    revision = null
    tag      = null
    type     = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
  }
}

# __generated__ by Terraform from "projects/storepulse-dev/locations/asia-south1/functions/storepulse-daily-monitor"
resource "google_cloudfunctions2_function" "daily_monitor" {
  description  = null
  kms_key_name = null
  labels       = {}
  location     = "asia-south1"
  name         = "storepulse-daily-monitor"
  project      = "storepulse-dev"
  build_config {
    docker_repository     = "projects/storepulse-dev/locations/asia-south1/repositories/gcf-artifacts"
    entry_point           = "daily_monitor"
    environment_variables = {}
    runtime               = "python312"
    service_account       = "projects/storepulse-dev/serviceAccounts/515079128787-compute@developer.gserviceaccount.com"
    worker_pool           = null
    automatic_update_policy {
    }
    source {
      storage_source {
        bucket     = "gcf-v2-sources-515079128787-asia-south1"
        generation = 1795671811777327
        object     = "storepulse-daily-monitor/function-source.zip"
      }
    }
  }
  service_config {
    all_traffic_on_latest_revision = true
    available_cpu                  = "0.1666"
    available_memory               = "256Mi"
    binary_authorization_policy    = null
    environment_variables = {
      LOG_EXECUTION_ID = "true"
    }
    ingress_settings                 = "ALLOW_ALL"
    max_instance_count               = 0
    max_instance_request_concurrency = 1
    min_instance_count               = 0
    service                          = "projects/storepulse-dev/locations/asia-south1/services/storepulse-daily-monitor"
    service_account_email            = "storepulse-runtime@storepulse-dev.iam.gserviceaccount.com"
    timeout_seconds                  = 300
    vpc_connector                    = null
    vpc_connector_egress_settings    = null
  }
}

# __generated__ by Terraform from "projects/storepulse-dev/serviceAccounts/storepulse-runtime@storepulse-dev.iam.gserviceaccount.com"
resource "google_service_account" "runtime" {
  account_id                   = "storepulse-runtime"
  create_ignore_already_exists = null
  description                  = null
  disabled                     = false
  display_name                 = "StorePulse Cloud Run Runtime"
  project                      = "storepulse-dev"
}

# __generated__ by Terraform from "projects/storepulse-dev/serviceAccounts/storepulse-scheduler@storepulse-dev.iam.gserviceaccount.com"
resource "google_service_account" "scheduler" {
  account_id                   = "storepulse-scheduler"
  create_ignore_already_exists = null
  description                  = null
  disabled                     = false
  display_name                 = "StorePulse Cloud Scheduler"
  project                      = "storepulse-dev"
}

# __generated__ by Terraform from "projects/storepulse-dev/locations/asia-south1/jobs/storepulse-daily-monitor-job"
resource "google_cloud_scheduler_job" "daily_monitor" {
  attempt_deadline = "180s"
  description      = null
  name             = "storepulse-daily-monitor-job"
  paused           = false
  project          = "storepulse-dev"
  region           = "asia-south1"
  schedule         = "0 6 * * *"
  time_zone        = "Asia/Kolkata"
  http_target {
    body        = null
    headers     = {}
    http_method = "POST"
    uri         = "https://storepulse-daily-monitor-onk6whm3ra-el.a.run.app/"
    oidc_token {
      audience              = "https://storepulse-daily-monitor-onk6whm3ra-el.a.run.app"
      service_account_email = "storepulse-scheduler@storepulse-dev.iam.gserviceaccount.com"
    }
  }
  retry_config {
    max_backoff_duration = "3600s"
    max_doublings        = 5
    max_retry_duration   = "0s"
    min_backoff_duration = "5s"
    retry_count          = 0
  }
}
