def test_contacts_crud_and_gps_notifications(client, user_headers):
    created = client.post(
        "/api/contacts",
        headers=user_headers,
        json={
            "name": "Samira Patel",
            "relationship_label": "Sister",
            "phone": "+1-555-0177",
            "email": "samira@example.local",
            "priority_order": 1,
        },
    )
    assert created.status_code == 201
    contact_id = created.json()["id"]

    listed = client.get("/api/contacts", headers=user_headers)
    assert listed.status_code == 200
    assert any(c["id"] == contact_id for c in listed.json())

    gps = client.post("/api/gps/simulate", headers=user_headers)
    assert gps.status_code == 200
    assert "openstreetmap.org" in gps.json()["osm_url"]

    # Immediate SOS escalation notifies active contacts
    sos = client.post(
        "/api/emergencies",
        headers=user_headers,
        json={
            "event_type": "sudden_fall",
            "severity": "high",
            "skip_countdown": True,
            "latitude": 37.779,
            "longitude": -122.415,
        },
    )
    assert sos.status_code == 201
    assert sos.json()["status"] == "escalated"
    assert len(sos.json()["notifications"]) >= 2

    notifs = client.get("/api/notifications", headers=user_headers)
    assert notifs.status_code == 200
    first_id = notifs.json()[0]["id"]

    ack = client.post(f"/api/notifications/{first_id}/acknowledge", headers=user_headers)
    assert ack.status_code == 200
    assert ack.json()["status"] == "acknowledged"

    deleted = client.delete(f"/api/contacts/{contact_id}", headers=user_headers)
    assert deleted.status_code == 204


def test_admin_analytics_audit_and_reports_exports(client, admin_headers):
    analytics = client.get("/api/admin/analytics", headers=admin_headers)
    assert analytics.status_code == 200
    assert analytics.json()["total_users"] >= 2

    audit = client.get("/api/admin/audit-logs", headers=admin_headers)
    assert audit.status_code == 200
    assert len(audit.json()) >= 1

    csv_resp = client.get("/api/reports/export/csv", headers=admin_headers)
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp.headers["content-type"]
    assert "Event Type" in csv_resp.text

    pdf_resp = client.get("/api/reports/export/pdf", headers=admin_headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")
