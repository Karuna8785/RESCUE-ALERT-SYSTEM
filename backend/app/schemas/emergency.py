from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class LocationCreate(BaseModel):
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    accuracy_meters: float = Field(default=10.0, ge=0.0, le=10000.0)
    speed_kmh: Optional[float] = Field(default=None, ge=0.0, le=400.0)
    source: str = Field(default="browser_gps", pattern="^(browser_gps|simulated_gps)$")
    address_label: str = Field(default="", max_length=255)
    emergency_event_id: Optional[int] = None


class LocationOut(BaseModel):
    id: int
    user_id: int
    emergency_event_id: Optional[int]
    latitude: float
    longitude: float
    accuracy_meters: float
    speed_kmh: Optional[float]
    source: str
    address_label: str
    osm_url: str = ""
    privacy_applied: str = "exact"
    recorded_at: datetime

    model_config = {"from_attributes": True}


class AlertHistoryOut(BaseModel):
    id: int
    emergency_event_id: int
    previous_status: Optional[str]
    new_status: str
    actor_user_id: Optional[int]
    action: str
    details: str
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationOut(BaseModel):
    id: int
    emergency_event_id: int
    contact_id: Optional[int]
    user_id: int
    channel: str
    recipient_label: str
    title: str
    message: str
    map_link: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class EmergencyCreateRequest(BaseModel):
    event_type: str = Field(pattern="^(road_accident|sudden_fall|abnormal_movement)$")
    severity: str = Field(default="high", pattern="^(low|medium|high|critical)$")
    confidence_score: float = Field(default=0.95, ge=0.0, le=1.0)
    notes: str = Field(default="Manual SOS / Emergency trigger", max_length=500)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    address_label: str = Field(default="", max_length=255)
    skip_countdown: bool = False


class EmergencyCancelRequest(BaseModel):
    reason: str = Field(default="User confirmed false alarm", max_length=255)


class EmergencyResolveRequest(BaseModel):
    notes: str = Field(default="Responder confirmed assistance complete", max_length=500)


class EmergencyDispatchRequest(BaseModel):
    responder_unit: str = Field(min_length=2, max_length=80)
    eta_minutes: int = Field(default=6, ge=1, le=180)
    notes: str = Field(default="Rescue unit dispatched", max_length=500)


class EmergencyEventOut(BaseModel):
    id: int
    user_id: int
    user_name: str = ""
    user_email: str = ""
    event_type: str
    severity: str
    status: str
    confidence_score: float
    is_false_positive: bool
    verification_deadline: Optional[datetime]
    verified_at: Optional[datetime]
    cancelled_reason: Optional[str]
    resolved_at: Optional[datetime]
    notes: str
    created_at: datetime
    updated_at: datetime
    latest_location: Optional[LocationOut] = None
    notifications: List[NotificationOut] = []
    history: List[AlertHistoryOut] = []

    model_config = {"from_attributes": True}


class DashboardSummaryOut(BaseModel):
    total_emergencies: int
    active_emergencies: int
    resolved_emergencies: int
    cancelled_emergencies: int
    fall_detection_count: int
    accident_detection_count: int
    abnormal_movement_count: int
    recent_alerts: List[EmergencyEventOut]
    latest_location: Optional[LocationOut]
    daily_trend: List[dict]
    category_breakdown: List[dict]
    active_model_version: str
