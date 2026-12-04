def test_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_register_login_and_profile(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "jordan.lee@example.com",
            "full_name": "Jordan Lee",
            "password": "StrongPass!2026",
            "phone": "+1-555-0155",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["email"] == "jordan.lee@example.com"
    assert data["user"]["role_name"] == "user"
    headers = {"Authorization": f"Bearer {data['access_token']}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Jordan Lee"

    upd = client.put(
        "/api/users/profile",
        headers=headers,
        json={"phone": "+1-555-0190", "medical_notes": "Penicillin allergy"},
    )
    assert upd.status_code == 200
    assert upd.json()["medical_notes"] == "Penicillin allergy"

    logout = client.post("/api/auth/logout", headers=headers)
    assert logout.status_code == 200


def test_invalid_login_rejected(client):
    resp = client.post(
        "/api/auth/login",
        json={"email": "alex.morgan@aegispulse.dev", "password": "wrong-password"},
    )
    assert resp.status_code == 401


def test_rbac_blocks_standard_user_from_admin(client, user_headers):
    resp = client.get("/api/admin/users", headers=user_headers)
    assert resp.status_code == 403
    logs = client.get("/api/admin/audit-logs", headers=user_headers)
    assert logs.status_code == 403
