def test_admin_can_dispatch_escalated_emergency_and_user_is_forbidden(client, user_headers, admin_headers):
    created = client.post(
        "/api/emergencies",
        headers=user_headers,
        json={
            "event_type": "road_accident",
            "severity": "critical",
            "skip_countdown": True,
            "latitude": 37.778,
            "longitude": -122.417,
        },
    )
    assert created.status_code == 201
    event_id = created.json()["id"]

    forbidden = client.post(
        f"/api/emergencies/{event_id}/dispatch",
        headers=user_headers,
        json={"responder_unit": "Medic-04", "eta_minutes": 5},
    )
    assert forbidden.status_code == 403

    dispatched = client.post(
        f"/api/emergencies/{event_id}/dispatch",
        headers=admin_headers,
        json={"responder_unit": "Medic-04", "eta_minutes": 5, "notes": "En route via Civic Blvd"},
    )
    assert dispatched.status_code == 200
    body = dispatched.json()
    assert body["status"] == "dispatched"
    assert any(h["new_status"] == "dispatched" and "Medic-04" in h["details"] for h in body["history"])
