# API Documentation

Base URL: `http://127.0.0.1:8000/api`  
Interactive OpenAPI / Swagger Docs: `http://127.0.0.1:8000/docs`

## Health
- `GET /api/health` — Service health status.

## Authentication (`/api/auth`)
- `POST /api/auth/register` — Register a new user and receive JWT bearer token.
- `POST /api/auth/login` — Authenticate with email + password and receive JWT bearer token.
- `POST /api/auth/logout` — Record logout audit log.
- `GET /api/auth/me` — Retrieve authenticated user profile.

## Users (`/api/users`)
- `GET /api/users/profile` — Get profile details.
- `PUT /api/users/profile` — Update full name, phone, and medical notes.
- `PUT /api/users/settings` — Update `location_privacy_mode`, countdown seconds, browser notifications, auto-escalation.
- `POST /api/users/change-password` — Change account password.

## Emergency Contacts (`/api/contacts`)
- `GET /api/contacts` — List user contacts sorted by priority.
- `POST /api/contacts` — Create emergency contact.
- `PUT /api/contacts/{id}` — Update emergency contact.
- `DELETE /api/contacts/{id}` — Delete emergency contact.

## IoT Sensors (`/api/sensors`)
- `GET /api/sensors/readings` — Retrieve recent MPU6050 / MAX30102 packets.
- `POST /api/sensors/readings` — Submit sensor packet, run AI classification, optionally create emergency.
- `POST /api/sensors/simulate` — Simulate `normal`, `sudden_fall`, `road_accident`, or `abnormal_movement`.

## AI Emergency Detection (`/api/ai`)
- `POST /api/ai/predict` — Run stateless Scikit-learn prediction with class probabilities.
- `POST /api/ai/train` — Retrain local RandomForest model and persist a new `AIModelVersion`.
- `GET /api/ai/models` — List registered local model versions and evaluation metrics.
- `GET /api/ai/predictions` — List prediction & emergency event history.

## Emergencies (`/api/emergencies`)
- `GET /api/emergencies/dashboard` — Dashboard KPIs, trends, latest location, and recent alerts.
- `GET /api/emergencies` — List emergency events (filterable by `status_filter`, `event_type`).
- `POST /api/emergencies` — Trigger emergency / manual SOS.
- `GET /api/emergencies/{id}` — Retrieve single event with locations, notifications, and transition history.
- `POST /api/emergencies/{id}/cancel` — Cancel false alarm.
- `POST /api/emergencies/{id}/escalate` — Escalate emergency and dispatch local alerts.
- `POST /api/emergencies/{id}/resolve` — Mark emergency resolved.

## GPS Tracking (`/api/gps`)
- `GET /api/gps/latest` — Latest GPS reading with OpenStreetMap URL.
- `GET /api/gps/history` — Recent GPS trail.
- `POST /api/gps/update` — Save browser or manual GPS reading.
- `POST /api/gps/simulate` — Generate simulated GPS movement.

## Notifications (`/api/notifications`)
- `GET /api/notifications` — List local simulated & browser notifications.
- `POST /api/notifications/{id}/acknowledge` — Acknowledge a notification.

## Admin (`/api/admin`) — Requires `admin` role (`analytics` allows `admin` or `responder`)
- `GET /api/admin/analytics` — Platform metrics and false alarm rate.
- `GET /api/admin/users` — List all users.
- `PATCH /api/admin/users/{id}` — Activate/deactivate user or assign role.
- `GET /api/admin/roles` — List roles and permissions.
- `PUT /api/admin/roles/{id}/permissions` — Update role permissions.
- `GET /api/admin/contacts` — List all contacts.
- `GET /api/admin/audit-logs` — View security & operations audit trail.

## Reports (`/api/reports`)
- `GET /api/reports/emergencies` — Search & filter emergency records (`search`, `event_type`, `status_filter`, `date_from`, `date_to`).
- `GET /api/reports/export/csv` — Download filtered CSV report.
- `GET /api/reports/export/pdf` — Download filtered PDF report.
