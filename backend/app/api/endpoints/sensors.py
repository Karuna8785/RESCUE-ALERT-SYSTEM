from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.ml.detector import get_detector
from app.ml.preprocessing import compute_kinematics
from app.ml.simulator import generate_sensor_sample
from app.models.sensor import SensorReading
from app.models.user import User
from app.schemas.sensor import (
    AIPredictionOut,
    SensorReadingCreate,
    SensorReadingOut,
    SensorSimulateRequest,
)
from app.services.emergency_service import create_emergency_event

router = APIRouter(prefix="/sensors", tags=["IoT Sensors"])


def _ingest_and_analyze(
    db: Session,
    user: User,
    reading_data: SensorReadingCreate,
) -> AIPredictionOut:
    accel_mag, gyro_mag = compute_kinematics(
        reading_data.accel_x,
        reading_data.accel_y,
        reading_data.accel_z,
        reading_data.gyro_x,
        reading_data.gyro_y,
        reading_data.gyro_z,
    )
    reading = SensorReading(
        user_id=user.id,
        device_id=reading_data.device_id,
        source=reading_data.source,
        accel_x=reading_data.accel_x,
        accel_y=reading_data.accel_y,
        accel_z=reading_data.accel_z,
        gyro_x=reading_data.gyro_x,
        gyro_y=reading_data.gyro_y,
        gyro_z=reading_data.gyro_z,
        heart_rate_bpm=reading_data.heart_rate_bpm,
        spo2_percent=reading_data.spo2_percent,
        accel_magnitude=accel_mag,
        gyro_magnitude=gyro_mag,
        scenario_hint=reading_data.scenario_hint,
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)

    prediction = get_detector().predict(
        accel_x=reading.accel_x,
        accel_y=reading.accel_y,
        accel_z=reading.accel_z,
        gyro_x=reading.gyro_x,
        gyro_y=reading.gyro_y,
        gyro_z=reading.gyro_z,
        heart_rate_bpm=reading.heart_rate_bpm,
        spo2_percent=reading.spo2_percent,
    )

    triggered_event_id = None
    if (
        reading_data.auto_trigger_emergency
        and prediction["is_emergency"]
        and not prediction["false_positive_risk"]
    ):
        ev = create_emergency_event(
            db=db,
            user=user,
            event_type=prediction["predicted_label"],
            severity=prediction["severity"],
            confidence_score=prediction["confidence_score"],
            notes=f"AI sensor detection from {reading.device_id} (accel={accel_mag:.2f} m/s², gyro={gyro_mag:.1f} deg/s)",
            sensor_reading_id=reading.id,
            latitude=reading_data.latitude,
            longitude=reading_data.longitude,
            address_label=reading_data.address_label or "",
        )
        triggered_event_id = ev.id

    return AIPredictionOut(
        **prediction,
        reading=SensorReadingOut.model_validate(reading),
        triggered_event_id=triggered_event_id,
    )


@router.get("/readings", response_model=List[SensorReadingOut])
def get_sensor_readings(
    limit: int = Query(default=40, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(SensorReading)
    if current_user.role.name not in ("admin", "responder"):
        query = query.filter(SensorReading.user_id == current_user.id)
    return query.order_by(SensorReading.recorded_at.desc(), SensorReading.id.desc()).limit(limit).all()


@router.post("/readings", response_model=AIPredictionOut)
def submit_sensor_reading(
    payload: SensorReadingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _ingest_and_analyze(db, current_user, payload)


@router.post("/simulate", response_model=AIPredictionOut)
def simulate_sensor_reading(
    payload: SensorSimulateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sample = generate_sensor_sample(payload.scenario)
    reading_in = SensorReadingCreate(
        device_id=payload.device_id,
        source="simulated_mpu6050",
        accel_x=sample["accel_x"],
        accel_y=sample["accel_y"],
        accel_z=sample["accel_z"],
        gyro_x=sample["gyro_x"],
        gyro_y=sample["gyro_y"],
        gyro_z=sample["gyro_z"],
        heart_rate_bpm=sample["heart_rate_bpm"] if payload.include_max30102 else None,
        spo2_percent=sample["spo2_percent"] if payload.include_max30102 else None,
        scenario_hint=sample["scenario_hint"],
        latitude=payload.latitude,
        longitude=payload.longitude,
        auto_trigger_emergency=payload.auto_trigger_emergency,
    )
    return _ingest_and_analyze(db, current_user, reading_in)
