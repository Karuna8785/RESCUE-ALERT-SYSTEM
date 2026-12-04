from app.ml.detector import EmergencyDetector
from app.ml.simulator import generate_sensor_sample
from app.ml.trainer import train_emergency_model


def test_local_model_training_and_classification(tmp_path):
    metrics = train_emergency_model(samples_per_class=200, n_estimators=40, artifact_dir=tmp_path)
    assert metrics["accuracy"] >= 0.90
    assert metrics["f1_score"] >= 0.90

    detector = EmergencyDetector(artifact_path=tmp_path / "latest_model.joblib")

    normal_sample = generate_sensor_sample("normal")
    pred_normal = detector.predict(
        accel_x=normal_sample["accel_x"],
        accel_y=normal_sample["accel_y"],
        accel_z=normal_sample["accel_z"],
        gyro_x=normal_sample["gyro_x"],
        gyro_y=normal_sample["gyro_y"],
        gyro_z=normal_sample["gyro_z"],
        heart_rate_bpm=normal_sample["heart_rate_bpm"],
        spo2_percent=normal_sample["spo2_percent"],
    )
    assert pred_normal["predicted_label"] == "normal"
    assert pred_normal["is_emergency"] is False

    accident_sample = generate_sensor_sample("road_accident")
    pred_accident = detector.predict(
        accel_x=accident_sample["accel_x"],
        accel_y=accident_sample["accel_y"],
        accel_z=accident_sample["accel_z"],
        gyro_x=accident_sample["gyro_x"],
        gyro_y=accident_sample["gyro_y"],
        gyro_z=accident_sample["gyro_z"],
        heart_rate_bpm=accident_sample["heart_rate_bpm"],
        spo2_percent=accident_sample["spo2_percent"],
    )
    assert pred_accident["predicted_label"] == "road_accident"
    assert pred_accident["is_emergency"] is True
    assert pred_accident["confidence_score"] >= 0.65


def test_ai_endpoints_predict_and_retrain(client, user_headers):
    models = client.get("/api/ai/models", headers=user_headers)
    assert models.status_code == 200
    assert len(models.json()) >= 1

    pred = client.post(
        "/api/ai/predict",
        headers=user_headers,
        json={
            "accel_x": 0.2,
            "accel_y": -0.1,
            "accel_z": 9.81,
            "gyro_x": 1.5,
            "gyro_y": -1.0,
            "gyro_z": 0.5,
            "heart_rate_bpm": 72,
            "spo2_percent": 98.5,
        },
    )
    assert pred.status_code == 200
    assert pred.json()["predicted_label"] == "normal"
    assert pred.json()["is_emergency"] is False

    retrain = client.post("/api/ai/train", headers=user_headers)
    assert retrain.status_code == 200
    assert retrain.json()["accuracy"] >= 0.9
