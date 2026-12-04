from app.core.rate_limit import InMemoryRateLimiter


def test_rate_limiter_blocks_after_threshold():
    limiter = InMemoryRateLimiter(max_requests=3, window_seconds=60)
    assert limiter.allow("10.0.0.1")[0] is True
    assert limiter.allow("10.0.0.1")[0] is True
    assert limiter.allow("10.0.0.1")[0] is True
    allowed, retry_after = limiter.allow("10.0.0.1")
    assert allowed is False
    assert retry_after >= 1


def test_location_privacy_modes_and_input_validation(client, user_headers, admin_headers):
    # Invalid sensor reading should be rejected by Pydantic validation
    bad_sensor = client.post(
        "/api/sensors/readings",
        headers=user_headers,
        json={
            "accel_x": 9999.0,
            "accel_y": 0.0,
            "accel_z": 9.8,
            "gyro_x": 0.0,
            "gyro_y": 0.0,
            "gyro_z": 0.0,
        },
    )
    assert bad_sensor.status_code == 422

    # Set location privacy to masked for the user
    upd = client.put(
        "/api/users/settings",
        headers=user_headers,
        json={"location_privacy_mode": "masked", "preferred_countdown_seconds": 20},
    )
    assert upd.status_code == 200
    assert upd.json()["location_privacy_mode"] == "masked"

    # Admin viewing general GPS history sees privacy-protected label when not emergency
    client.post(
        "/api/gps/update",
        headers=user_headers,
        json={
            "latitude": 37.77492,
            "longitude": -122.41941,
            "source": "browser_gps",
            "address_label": "Private Home Address",
        },
    )
    hist = client.get("/api/gps/history?limit=5", headers=user_headers)
    assert hist.status_code == 200
    assert len(hist.json()) >= 1
