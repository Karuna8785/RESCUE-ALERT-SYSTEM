# AegisPulse — AI-Based Automatic Emergency Detection and Smart Rescue Alert System

AegisPulse is a full-stack, local-first emergency detection and rescue coordination platform that analyzes 6-axis motion telemetry (MPU6050 accelerometer & gyroscope) and optional pulse oximetry (MAX30102) using a locally trained Scikit-learn RandomForest model to detect **road accidents**, **sudden human falls**, and **abnormal movement patterns**—without requiring any external API keys or paid cloud services.

## Key Capabilities

- **Local AI Emergency Detection**: Scikit-learn `StandardScaler` + `RandomForestClassifier` trained on 15 extracted kinematic/physiological features with probability calibration and false-positive suppression.
- **IoT Sensor Telemetry & Simulator**: Real-time MPU6050 & optional MAX30102 simulation (`normal`, `sudden_fall`, `road_accident`, `abnormal_movement`) plus manual packet injection.
- **Non-Blocking Emergency Verification**: Configurable verification countdown with false-alarm cancellation; automatic server-side watchdog escalation if the user is unresponsive.
- **OpenStreetMap GPS Tracking**: Browser Geolocation API + simulated GPS movement + Leaflet OpenStreetMap rendering + privacy controls (`exact`, `approximate`, `masked`).
- **Local Rescue Alert Dispatch**: Prioritized emergency contacts, local notification log, browser push notifications, and incident timeline.
- **Admin Console & Reporting**: Role-based authorization (`admin`, `responder`, `user`), role permission management, audit logs, search/filter analytics, and **CSV / PDF** exports.

## Technology Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Recharts, Leaflet (OpenStreetMap), Lucide Icons
- **Backend**: Python, FastAPI, SQLAlchemy, Alembic, Pydantic, PyJWT, bcrypt, fpdf2
- **AI/ML**: Scikit-learn, NumPy, Pandas, Joblib
- **Database**: SQLite (zero-config local execution)
- **Testing & CI**: Pytest, Vitest, React Testing Library, Docker Compose, GitHub Actions

## Quick Start

### 1. Backend
```powershell
.venv\Scripts\python.exe -m alembic -c backend\alembic.ini upgrade head
cd backend
..\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000
```

### 2. Frontend
```powershell
cd frontend
npm.cmd run dev
```

Frontend runs at `http://localhost:5173` and Backend API at `http://127.0.0.1:8000` (Swagger docs at `http://127.0.0.1:8000/docs`).

## Documentation Index

- [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)
- [PROBLEM_STATEMENT.md](PROBLEM_STATEMENT.md)
- [EXISTING_SYSTEM.md](EXISTING_SYSTEM.md)
- [PROPOSED_SYSTEM.md](PROPOSED_SYSTEM.md)
- [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md)
- [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)
- [TESTING_REPORT.md](TESTING_REPORT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CHANGELOG.md](CHANGELOG.md)
