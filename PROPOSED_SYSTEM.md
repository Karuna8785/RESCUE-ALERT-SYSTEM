# Proposed System

AegisPulse resolves these gaps through an integrated, autonomous, local-first architecture:

1. **15-Feature Kinematic & Biometric Pipeline**: Extracts magnitude, net G-force, planar acceleration, tilt angle, rotational energy, impact index, heart rate, and SpO2 from MPU6050 + MAX30102 streams.
2. **Local Scikit-learn Classification**: Trains and runs a calibrated `RandomForestClassifier` locally via Joblib, with false-positive suppression based on confidence and kinematic energy thresholds.
3. **Server-Enforced Countdown Escalation**: When an emergency is detected, a countdown begins (`pending_verification`). Both client polling and a FastAPI background watchdog ensure automatic transition to `escalated` if the deadline elapses without user cancellation.
4. **OpenStreetMap + Privacy Controls**: Uses Leaflet + OpenStreetMap (no API key) with user-configurable `exact`, `approximate`, and `masked` location privacy modes.
5. **Auditable Local Dispatch & Reporting**: Dispatches local contact notifications and browser notifications, logs all actions in `audit_logs`, and exports filtered reports to CSV and PDF.
