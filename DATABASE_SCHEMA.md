# Database Schema

AegisPulse uses SQLAlchemy 2.x ORM with Alembic migrations and SQLite (`backend/rescue_system.db`).

## Tables (10)

1. **`roles`**: `id`, `name` (unique), `description`, `permissions` (JSON list), `created_at`
2. **`users`**: `id`, `email` (unique, indexed), `full_name`, `hashed_password` (bcrypt), `phone`, `role_id` (FK -> `roles.id`), `is_active`, `location_privacy_mode`, `preferred_countdown_seconds`, `browser_notifications_enabled`, `auto_escalate_enabled`, `medical_notes`, `created_at`, `updated_at`
3. **`emergency_contacts`**: `id`, `user_id` (FK -> `users.id`), `name`, `relationship_label`, `phone`, `email`, `priority_order` (CHECK 1–10), `is_active`, `notify_on_fall`, `notify_on_accident`, `notify_on_abnormal`, `created_at`
4. **`sensor_readings`**: `id`, `user_id` (FK -> `users.id`), `device_id`, `source`, `accel_x`, `accel_y`, `accel_z`, `gyro_x`, `gyro_y`, `gyro_z`, `heart_rate_bpm`, `spo2_percent`, `accel_magnitude`, `gyro_magnitude`, `scenario_hint`, `recorded_at`
5. **`ai_model_versions`**: `id`, `version_tag` (unique), `algorithm`, `accuracy`, `f1_score`, `precision_score`, `recall_score`, `training_samples`, `feature_names`, `artifact_path`, `is_active`, `trained_at`
6. **`emergency_events`**: `id`, `user_id` (FK -> `users.id`), `event_type`, `severity`, `status`, `confidence_score`, `is_false_positive`, `model_version_id` (FK -> `ai_model_versions.id`), `sensor_reading_id` (FK -> `sensor_readings.id`), `verification_deadline`, `verified_at`, `cancelled_reason`, `resolved_at`, `notes`, `created_at`, `updated_at`
7. **`emergency_locations`**: `id`, `user_id` (FK -> `users.id`), `emergency_event_id` (FK -> `emergency_events.id`), `latitude`, `longitude`, `accuracy_meters`, `speed_kmh`, `source`, `address_label`, `recorded_at`
8. **`notifications`**: `id`, `emergency_event_id` (FK -> `emergency_events.id`), `contact_id` (FK -> `emergency_contacts.id`), `user_id` (FK -> `users.id`), `channel`, `recipient_label`, `title`, `message`, `map_link`, `status`, `created_at`
9. **`alert_history`**: `id`, `emergency_event_id` (FK -> `emergency_events.id`), `previous_status`, `new_status`, `actor_user_id` (FK -> `users.id`), `action`, `details`, `created_at`
10. **`audit_logs`**: `id`, `user_id` (FK -> `users.id`), `action`, `resource_type`, `resource_id`, `ip_address`, `user_agent`, `status_code`, `details`, `created_at`

## Migrations

Managed via Alembic (`backend/alembic/versions/54ded782ef56_initial_schema.py`).
