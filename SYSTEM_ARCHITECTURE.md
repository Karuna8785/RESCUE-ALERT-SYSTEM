# System Architecture

## High-Level Architecture

```
+-------------------------------------------------------------------+
|                     React + TypeScript Frontend                   |
|  14 Pages | Cream/Burgundy/Dusty-Pink UI | Recharts | Leaflet OSM |
+---------------------------------+---------------------------------+
                                  | REST / JSON (Bearer JWT)
                                  v
+-------------------------------------------------------------------+
|                        FastAPI Application                        |
|  Rate Limiter | CORS | RBAC Dependencies | Background Watchdog    |
+----+--------------------+--------------------+--------------------+
     |                    |                    |
     v                    v                    v
+-----------+    +------------------+    +--------------------+
| Auth/RBAC |    | Local AI/ML      |    | Rescue Services    |
| PyJWT     |    | Scikit-learn RF  |    | Escalation, GPS,   |
| bcrypt    |    | Joblib Pipeline  |    | Local Notifs, PDF  |
+-----+-----+    +--------+---------+    +---------+----------+
      |                   |                        |
      +-------------------+------------------------+
                          v
+-------------------------------------------------------------------+
|                  SQLAlchemy ORM + Alembic + SQLite                |
|  10 Relational Tables (Users, Roles, Sensors, Events, Logs, ...)  |
+-------------------------------------------------------------------+
```

## Non-Blocking Verification Flow

1. Sensor packet arrives at `/api/sensors/readings` or `/api/sensors/simulate`.
2. `EmergencyDetector.predict()` classifies the motion (`normal`, `sudden_fall`, `road_accident`, `abnormal_movement`).
3. If an emergency is confirmed, `create_emergency_event()` sets `status = "pending_verification"` and `verification_deadline = now + preferred_countdown_seconds`.
4. The UI displays `EmergencyCountdownModal`, allowing the user to cancel (`cancelled_false_alarm`) or escalate immediately.
5. If the user does not respond before `verification_deadline`, FastAPI's `_escalation_watchdog` (plus lazy checks on API reads) automatically transitions the event to `escalated` and calls `dispatch_local_notifications()`.
