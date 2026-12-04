from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class ContactCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    relationship_label: str = Field(default="Family", max_length=60)
    phone: str = Field(min_length=5, max_length=30)
    email: str = Field(default="", max_length=255)
    priority_order: int = Field(default=1, ge=1, le=10)
    is_active: bool = True
    notify_on_fall: bool = True
    notify_on_accident: bool = True
    notify_on_abnormal: bool = True


class ContactUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    relationship_label: Optional[str] = Field(default=None, max_length=60)
    phone: Optional[str] = Field(default=None, min_length=5, max_length=30)
    email: Optional[str] = Field(default=None, max_length=255)
    priority_order: Optional[int] = Field(default=None, ge=1, le=10)
    is_active: Optional[bool] = None
    notify_on_fall: Optional[bool] = None
    notify_on_accident: Optional[bool] = None
    notify_on_abnormal: Optional[bool] = None


class ContactOut(BaseModel):
    id: int
    user_id: int
    name: str
    relationship_label: str
    phone: str
    email: str
    priority_order: int
    is_active: bool
    notify_on_fall: bool
    notify_on_accident: bool
    notify_on_abnormal: bool
    created_at: datetime

    model_config = {"from_attributes": True}
