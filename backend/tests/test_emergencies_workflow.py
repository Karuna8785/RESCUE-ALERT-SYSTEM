from datetime import datetime, timedelta, timezone

from app.db.session import get_db
from app.main import app
from app.models.emergency import EmergencyEvent
from app.services.emergency_service import process_expired_verifications


def test_sensor_simulation_triggers_and_cancels_false_alarm(client, user_headers):
    sim = client.post(
        "/api/sensors/simulate",
        headers=user_headers,
        json={
            "scenario": "sudden_fall",
            "include_max30102": True,
            "latitude": 37.781,
            "longitude": -122.411,
            "auto_trigger_emergency": True,
        },
    )
    assert sim.status_code == 200
    payload = sim.json()
    assert payload["predicted_label"] in ("sudden_fall", "road_accident", "abnormal_movement")
    event_id = payload["triggered_event_id"]
    assert event_id is not None

    cancel_resp = client.post(
        f"/api/emergencies/{event_id}/cancel",
        headers=user_headers,
        json={"reason": "Dropped phone, I am okay"},
    )
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "cancelled_false_alarm"
    assert cancel_resp.json()["is_false_positive"] is True


def test_countdown_expiry_auto_escalates_without_blocking(client, user_headers):
    created = client.post(
        "/api/emergencies",
        headers=user_headers,
        json={
            "event_type": "road_accident",
            "severity": "critical",
            "confidence_score": 0.97,
            "notes": "Unresponsive user countdown test",
            "latitude": 37.775,
            "longitude": -122.418,
            "skip_countdown": False,
        },
    )
    assert created.status_code == 201
    event_id = created.json()["id"]
    assert created.json()["status"] == "pending_verification"

    # Force verification_deadline into the past to simulate unresponsive user
    override_gen = app.dependency_overrides[get_db]()
    db = next(override_gen)
    try:
        ev = db.query(EmergencyEvent).filter(EmergencyEvent.id == event_id).first()
        ev.verification_deadline = datetime.now(timezone.utc) - timedelta(seconds=5)
        db.commit()
        escalated_count = process_expired_verifications(db)
        assert escalated_count >= 1
    finally:
        db.close()

    fetched = client.get(f"/api/emergencies/{event_id}", headers=user_headers)
    assert fetched.status_code == 200
    data = fetched.json()
    assert data["status"] == "escalated"
    assert len(data["notifications"]) >= 1

    resolved = client.post(
        f"/api/emergencies/{event_id}/resolve",
        headers=user_headers,
        json={"notes": "Ambulance arrived"},
    )
    assert resolved.status_code == 200
    assert resolved.json()["status"] == "resolved"
