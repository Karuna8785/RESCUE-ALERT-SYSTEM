import json
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.ml.detector import get_detector
from app.ml.preprocessing import compute_kinematics
from app.ml.simulator import generate_sensor_sample
from app.ml.trainer import train_emergency_model
from app.models.audit import AuditLog
from app.models.contact import EmergencyContact
from app.models.emergency import AlertHistory, EmergencyEvent, EmergencyLocation
from app.models.ml_version import AIModelVersion
from app.models.notification import Notification
from app.models.role import Role
from app.models.sensor import SensorReading
from app.models.user import User
from app.services.gps_service import build_osm_url


def seed_database(db: Session) -> None:
    settings = get_settings()

    # 1. Roles
    roles_spec = [
        (
            "admin",
            "Platform administrator with user, role, audit, and system analytics access",
            ["users:manage", "contacts:manage", "emergencies:manage", "analytics:view", "audit:view", "ml:train"],
        ),
        (
            "responder",
            "Rescue dispatch operator monitoring active emergencies",
            ["emergencies:manage", "analytics:view", "sensors:view"],
        ),
        (
            "user",
            "Standard monitored user with personal dashboard, sensors, contacts, and GPS",
            ["sensors:write", "contacts:self", "emergencies:self", "reports:self"],
        ),
    ]
    role_map = {}
    for name, desc, perms in roles_spec:
        role = db.query(Role).filter(Role.name == name).first()
        if not role:
            role = Role(name=name, description=desc, permissions=json.dumps(perms))
            db.add(role)
            db.flush()
        role_map[name] = role

    # 2. Users
    admin_user = db.query(User).filter(User.email == settings.SEED_ADMIN_EMAIL).first()
    if not admin_user:
        admin_user = User(
            email=settings.SEED_ADMIN_EMAIL,
            full_name="Dr. Elena Vance",
            hashed_password=hash_password(settings.SEED_ADMIN_PASSWORD),
            phone="+1-555-0100",
            role_id=role_map["admin"].id,
            is_active=True,
            location_privacy_mode="exact",
            preferred_countdown_seconds=15,
            medical_notes="Rescue Operations Lead — No alerts",
        )
        db.add(admin_user)
        db.flush()

    demo_user = db.query(User).filter(User.email == settings.SEED_USER_EMAIL).first()
    if not demo_user:
        demo_user = User(
            email=settings.SEED_USER_EMAIL,
            full_name="Alex Morgan",
            hashed_password=hash_password(settings.SEED_USER_PASSWORD),
            phone="+1-555-0142",
            role_id=role_map["user"].id,
            is_active=True,
            location_privacy_mode="exact",
            preferred_countdown_seconds=15,
            medical_notes="Mild asthma; carries rescue inhaler",
        )
        db.add(demo_user)
        db.flush()

    # 3. AI Model Version (load existing artifact if present, else train)
    active_model = db.query(AIModelVersion).filter(AIModelVersion.is_active.is_(True)).first()
    if not active_model:
        detector = get_detector()
        if detector.artifact_path.exists():
            bundle = detector.ensure_loaded()
            m_info = bundle.get("metrics", {})
            active_model = AIModelVersion(
                version_tag=bundle["version_tag"],
                algorithm=bundle["algorithm"],
                accuracy=float(m_info.get("accuracy", 0.96)),
                f1_score=float(m_info.get("f1_score", 0.96)),
                precision_score=float(m_info.get("precision_score", 0.96)),
                recall_score=float(m_info.get("recall_score", 0.96)),
                training_samples=int(m_info.get("training_samples", 2400)),
                feature_names=json.dumps(bundle.get("feature_names", [])),
                artifact_path=str(detector.artifact_path),
                is_active=True,
            )
            db.add(active_model)
            db.flush()
        else:
            metrics = train_emergency_model()
            active_model = AIModelVersion(
                version_tag=metrics["version_tag"],
                algorithm=metrics["algorithm"],
                accuracy=metrics["accuracy"],
                f1_score=metrics["f1_score"],
                precision_score=metrics["precision_score"],
                recall_score=metrics["recall_score"],
                training_samples=metrics["training_samples"],
                feature_names=metrics["feature_names"],
                artifact_path=metrics["artifact_path"],
                is_active=True,
            )
            db.add(active_model)
            db.flush()
            detector.reload()

    # 4. Emergency Contacts for demo user
    if db.query(EmergencyContact).filter(EmergencyContact.user_id == demo_user.id).count() == 0:
        contacts = [
            EmergencyContact(
                user_id=demo_user.id,
                name="Maya Morgan",
                relationship_label="Spouse",
                phone="+1-555-0188",
                email="maya.morgan@example.local",
                priority_order=1,
            ),
            EmergencyContact(
                user_id=demo_user.id,
                name="Dr. Marcus Chen",
                relationship_label="Primary Physician",
                phone="+1-555-0199",
                email="m.chen@clinic.local",
                priority_order=2,
            ),
            EmergencyContact(
                user_id=demo_user.id,
                name="Metro Rescue Dispatch",
                relationship_label="Local EMS Desk",
                phone="+1-555-0911",
                email="dispatch@rescue.local",
                priority_order=3,
            ),
        ]
        db.add_all(contacts)
        db.flush()

    # 5. Seed baseline GPS, sensor readings, and sample emergency history if empty
    if db.query(EmergencyEvent).count() == 0:
        now = datetime.now(timezone.utc)
        base_lat, base_lon = 37.7749, -122.4194

        loc_init = EmergencyLocation(
            user_id=demo_user.id,
            latitude=base_lat,
            longitude=base_lon,
            accuracy_meters=8.5,
            speed_kmh=0.0,
            source="simulated_gps",
            address_label="Market St & 5th, San Francisco",
            recorded_at=now - timedelta(minutes=25),
        )
        db.add(loc_init)

        # Sample sensor readings
        for idx, scenario in enumerate(["normal", "normal", "sudden_fall", "road_accident", "abnormal_movement"]):
            sample = generate_sensor_sample(scenario)
            amag, gmag = compute_kinematics(
                sample["accel_x"], sample["accel_y"], sample["accel_z"],
                sample["gyro_x"], sample["gyro_y"], sample["gyro_z"],
            )
            sr = SensorReading(
                user_id=demo_user.id,
                device_id="MPU6050-SIM-01",
                source="simulated_mpu6050",
                accel_x=sample["accel_x"],
                accel_y=sample["accel_y"],
                accel_z=sample["accel_z"],
                gyro_x=sample["gyro_x"],
                gyro_y=sample["gyro_y"],
                gyro_z=sample["gyro_z"],
                heart_rate_bpm=sample["heart_rate_bpm"],
                spo2_percent=sample["spo2_percent"],
                accel_magnitude=amag,
                gyro_magnitude=gmag,
                scenario_hint=scenario,
                recorded_at=now - timedelta(minutes=30 - idx * 5),
            )
            db.add(sr)
            db.flush()

            if scenario != "normal":
                status_val = "resolved" if scenario == "sudden_fall" else ("cancelled_false_alarm" if scenario == "abnormal_movement" else "escalated")
                ev = EmergencyEvent(
                    user_id=demo_user.id,
                    event_type=scenario,
                    severity="critical" if scenario == "road_accident" else ("high" if scenario == "sudden_fall" else "medium"),
                    status=status_val,
                    confidence_score=0.94 if scenario == "road_accident" else 0.89,
                    is_false_positive=(status_val == "cancelled_false_alarm"),
                    model_version_id=active_model.id,
                    sensor_reading_id=sr.id,
                    verification_deadline=now - timedelta(minutes=20 - idx * 4),
                    verified_at=now - timedelta(minutes=20 - idx * 4),
                    resolved_at=(now - timedelta(minutes=10)) if status_val == "resolved" else None,
                    cancelled_reason="Minor stumble recovered immediately" if status_val == "cancelled_false_alarm" else None,
                    notes=f"Seeded {scenario.replace('_', ' ')} telemetry verification",
                    created_at=now - timedelta(minutes=22 - idx * 4),
                )
                db.add(ev)
                db.flush()

                lat = base_lat + idx * 0.0042
                lon = base_lon - idx * 0.0038
                ev_loc = EmergencyLocation(
                    user_id=demo_user.id,
                    emergency_event_id=ev.id,
                    latitude=lat,
                    longitude=lon,
                    accuracy_meters=9.0,
                    speed_kmh=48.0 if scenario == "road_accident" else 1.2,
                    source="simulated_gps",
                    address_label=f"Sector {idx + 1}, Civic Corridor",
                    recorded_at=ev.created_at,
                )
                db.add(ev_loc)
                db.add(
                    AlertHistory(
                        emergency_event_id=ev.id,
                        previous_status=None,
                        new_status=status_val,
                        actor_user_id=demo_user.id,
                        action="seeded_event",
                        details=f"Initial telemetry event ({scenario})",
                        created_at=ev.created_at,
                    )
                )
                if status_val in ("escalated", "resolved"):
                    db.add(
                        Notification(
                            emergency_event_id=ev.id,
                            user_id=demo_user.id,
                            channel="local_simulation",
                            recipient_label="Maya Morgan (Spouse • +1-555-0188)",
                            title=f"Emergency Alert: {scenario.replace('_', ' ').title()}",
                            message=f"[SIMULATED LOCAL DISPATCH] Alert for Alex Morgan at {lat:.4f}, {lon:.4f}.",
                            map_link=build_osm_url(lat, lon),
                            status="sent_local",
                            created_at=ev.created_at,
                        )
                    )

        db.add(
            AuditLog(
                user_id=admin_user.id,
                action="system_initialized",
                resource_type="system",
                resource_id="bootstrap",
                ip_address="127.0.0.1",
                status_code=200,
                details="Initial roles, seeded accounts, local Scikit-learn model, and sample telemetry created.",
            )
        )

    db.commit()
