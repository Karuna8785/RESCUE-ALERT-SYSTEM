from datetime import datetime
from typing import Dict, Optional
from pydantic import BaseModel, Field


class SensorReadingCreate(BaseModel):
    device_id: str = Field(default="MPU6050-SIM-01", max_length=64)
    source: str = Field(default="simulated_mpu6050", max_length=40)
    accel_x: float = Field(ge=-200.0, le=200.0)
    accel_y: float = Field(ge=-200.0, le=200.0)
    accel_z: float = Field(ge=-200.0, le=200.0)
    gyro_x: float = Field(ge=-2000.0, le=2000.0)
    gyro_y: float = Field(ge=-2000.0, le=2000.0)
    gyro_z: float = Field(ge=-2000.0, le=2000.0)
    heart_rate_bpm: Optional[float] = Field(default=None, ge=25.0, le=240.0)
    spo2_percent: Optional[float] = Field(default=None, ge=50.0, le=100.0)
    scenario_hint: Optional[str] = Field(default=None, max_length=50)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    address_label: Optional[str] = Field(default=None, max_length=255)
    auto_trigger_emergency: bool = True


class SensorSimulateRequest(BaseModel):
    scenario: str = Field(default="normal", pattern="^(normal|sudden_fall|road_accident|abnormal_movement)$")
    device_id: str = Field(default="MPU6050-SIM-01", max_length=64)
    include_max30102: bool = True
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    auto_trigger_emergency: bool = True


class SensorReadingOut(BaseModel):
    id: int
    user_id: int
    device_id: str
    source: str
    accel_x: float
    accel_y: float
    accel_z: float
    gyro_x: float
    gyro_y: float
    gyro_z: float
    heart_rate_bpm: Optional[float]
    spo2_percent: Optional[float]
    accel_magnitude: float
    gyro_magnitude: float
    scenario_hint: Optional[str]
    recorded_at: datetime

    model_config = {"from_attributes": True}


class AIPredictionOut(BaseModel):
    predicted_label: str
    is_emergency: bool
    confidence_score: float
    severity: str
    false_positive_risk: bool
    probabilities: Dict[str, float]
    accel_magnitude: float
    gyro_magnitude: float
    model_version: str
    reading: Optional[SensorReadingOut] = None
    triggered_event_id: Optional[int] = None


class AIModelVersionOut(BaseModel):
    id: int
    version_tag: str
    algorithm: str
    accuracy: float
    f1_score: float
    precision_score: float
    recall_score: float
    training_samples: int
    feature_names: str
    is_active: bool
    trained_at: datetime

    model_config = {"from_attributes": True}
