from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class EmergencyEvent(Base):
    __tablename__ = "emergency_events"
    __table_args__ = (
        Index("ix_emergency_user_status", "user_id", "status"),
        Index("ix_emergency_type_created", "event_type", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="high")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending_verification", index=True)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    is_false_positive: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    model_version_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("ai_model_versions.id", ondelete="SET NULL"), nullable=True)
    sensor_reading_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("sensor_readings.id", ondelete="SET NULL"), nullable=True)

    verification_deadline: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user = relationship("User", back_populates="emergency_events")
    model_version = relationship("AIModelVersion", back_populates="emergency_events")
    sensor_reading = relationship("SensorReading", back_populates="emergency_events")
    locations = relationship("EmergencyLocation", back_populates="emergency_event", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="emergency_event", cascade="all, delete-orphan")
    history = relationship("AlertHistory", back_populates="emergency_event", cascade="all, delete-orphan")


class EmergencyLocation(Base):
    __tablename__ = "emergency_locations"
    __table_args__ = (
        Index("ix_location_user_recorded", "user_id", "recorded_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    emergency_event_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("emergency_events.id", ondelete="CASCADE"), nullable=True, index=True)

    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    accuracy_meters: Mapped[float] = mapped_column(Float, default=12.0, nullable=False)
    speed_kmh: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    source: Mapped[str] = mapped_column(String(30), default="simulated_gps", nullable=False)
    address_label: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    user = relationship("User", back_populates="locations")
    emergency_event = relationship("EmergencyEvent", back_populates="locations")


class AlertHistory(Base):
    __tablename__ = "alert_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    emergency_event_id: Mapped[int] = mapped_column(Integer, ForeignKey("emergency_events.id", ondelete="CASCADE"), nullable=False, index=True)
    previous_status: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    new_status: Mapped[str] = mapped_column(String(32), nullable=False)
    actor_user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    details: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    emergency_event = relationship("EmergencyEvent", back_populates="history")
