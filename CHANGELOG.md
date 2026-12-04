# Changelog

## [1.0.0] - 2026-12-04
### Added
- FastAPI backend with JWT authentication, bcrypt password hashing, RBAC, rate limiting, and audit logging.
- 10-table SQLite schema managed with SQLAlchemy 2.x and Alembic migrations.
- Local Scikit-learn RandomForest emergency classifier (`normal`, `sudden_fall`, `road_accident`, `abnormal_movement`) with Joblib persistence and false-positive filtering.
- MPU6050 + optional MAX30102 sensor simulation and manual injection endpoints.
- Non-blocking emergency verification countdown with server-side watchdog auto-escalation.
- OpenStreetMap Leaflet integration, browser geolocation, simulated GPS, and privacy modes (`exact`, `approximate`, `masked`).
- Local notification dispatch queue, browser notifications, and CSV/PDF report exports.
- 14-page React + TypeScript + Tailwind frontend adhering to the Cream/Burgundy/Dusty-Pink design system.
- Dockerfiles, `docker-compose.yml`, GitHub Actions CI workflow, Pytest suite, Vitest suite, and 12 documentation files.
