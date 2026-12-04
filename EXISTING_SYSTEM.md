# Existing System

Conventional personal safety and incident reporting systems typically exhibit the following limitations:

1. **Manual SOS Triggering**: Most emergency apps rely on the user pressing a physical or screen SOS button, which fails if the victim is incapacitated.
2. **Naive Threshold Rules**: Legacy fall detectors trigger solely on single-axis acceleration peaks (`|a| > threshold`), leading to frequent false alarms and alert fatigue.
3. **Cloud/API Key Lock-In**: Existing platforms depend on Google Maps APIs, paid SMS gateways (Twilio), or hosted LLM/ML endpoints, preventing offline or zero-cost local deployment.
4. **Fragmented Tooling**: Sensor telemetry, location history, contact management, and incident reporting are rarely unified in a single auditable platform with RBAC.
