import {
  to = google_cloud_run_v2_service.dashboard
  id = "projects/storepulse-dev/locations/asia-south1/services/storepulse-dashboard"
}

import {
  to = google_cloudfunctions2_function.daily_monitor
  id = "projects/storepulse-dev/locations/asia-south1/functions/storepulse-daily-monitor"
}

import {
  to = google_cloud_scheduler_job.daily_monitor
  id = "projects/storepulse-dev/locations/asia-south1/jobs/storepulse-daily-monitor-job"
}

import {
  to = google_bigquery_dataset.storepulse_analytics
  id = "projects/storepulse-dev/datasets/storepulse_analytics"
}

import {
  to = google_bigquery_dataset.storepulse_curated
  id = "projects/storepulse-dev/datasets/storepulse_curated"
}

import {
  to = google_bigquery_dataset.storepulse_curated_expanded
  id = "projects/storepulse-dev/datasets/storepulse_curated_expanded"
}

import {
  to = google_bigquery_dataset.storepulse_raw
  id = "projects/storepulse-dev/datasets/storepulse_raw"
}

import {
  to = google_bigquery_dataset.storepulse_raw_expanded
  id = "projects/storepulse-dev/datasets/storepulse_raw_expanded"
}

import {
  to = google_bigquery_dataset.storepulse_staging
  id = "projects/storepulse-dev/datasets/storepulse_staging"
}

import {
  to = google_service_account.runtime
  id = "projects/storepulse-dev/serviceAccounts/storepulse-runtime@storepulse-dev.iam.gserviceaccount.com"
}

import {
  to = google_service_account.scheduler
  id = "projects/storepulse-dev/serviceAccounts/storepulse-scheduler@storepulse-dev.iam.gserviceaccount.com"
}
