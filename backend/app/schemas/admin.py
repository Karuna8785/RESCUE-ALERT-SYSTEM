from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class AdminUserUpdate(BaseModel):
    is_active: Optional[bool] = None
    role_name: Optional[str] = Field(default=None, pattern="^(admin|responder|user)$")


class RolePermissionsUpdate(BaseModel):
    permissions: List[str]


class AuditLogOut(BaseModel):
    id: int
    user_id: Optional[int]
    user_email: str = ""
    action: str
    resource_type: str
    resource_id: Optional[str]
    ip_address: str
    status_code: int
    details: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AdminAnalyticsOut(BaseModel):
    total_users: int
    active_users: int
    total_contacts: int
    total_sensor_readings: int
    total_emergencies: int
    active_emergencies: int
    false_alarm_rate: float
    total_notifications_sent: int
    events_by_type: List[dict]
    events_by_status: List[dict]
    model_accuracy: float
    model_version: str
