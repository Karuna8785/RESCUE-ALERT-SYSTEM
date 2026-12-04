from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class SensorReading(Base):
    __tablename__ = "sensor_readings"
    __table_args__ = (
        Index("ix_sensor_user_recorded", "user_id", "recorded_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id: Mapped[str] = mapped_column(String(64), default="MPU6050-SIM-01", nullable=False)
    source: Mapped[str] = mapped_column(String(40), default="simulated_mpu6050", nullable=False)

    # MPU6050 Accelerometer (m/s^2) and Gyroscope (deg/s)
    accel_x: Mapped[float] = mapped_column(Float, nullable=False)
    accel_y: Mapped[float] = mapped_column(Float, nullable=False)
    accel_z: Mapped[float] = mapped_column(Float, nullable=False)
    gyro_x: Mapped[float] = mapped_column(Float, nullable=False)
    gyro_y: Mapped[float] = mapped_column(Float, nullable=False)
    gyro_z: Mapped[float] = mapped_column(Float, nullable=False)

    # Optional MAX30102 pulse oximeter readings
    heart_rate_bpm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    spo2_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Computed kinematics & optional label
    accel_magnitude: Mapped[float] = mapped_column(Float, nullable=False, default=9.81)
    gyro_magnitude: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    scenario_hint: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    user = relationship("User", back_populates="sensor_readings")
    emergency_events = relationship("EmergencyEvent", back_populates="sensor_reading")
