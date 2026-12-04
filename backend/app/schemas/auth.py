from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=8, max_length=128)
    phone: str = Field(default="", max_length=30)


class RoleSummary(BaseModel):
    id: int
    name: str
    description: str
    permissions: List[str] = []


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    phone: str
    role_name: str
    is_active: bool
    location_privacy_mode: str
    preferred_countdown_seconds: int
    browser_notifications_enabled: bool
    auto_escalate_enabled: bool
    medical_notes: str

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=30)
    medical_notes: Optional[str] = Field(default=None, max_length=500)


class UserSettingsUpdate(BaseModel):
    location_privacy_mode: Optional[str] = Field(default=None, pattern="^(exact|approximate|masked)$")
    preferred_countdown_seconds: Optional[int] = Field(default=None, ge=5, le=60)
    browser_notifications_enabled: Optional[bool] = None
    auto_escalate_enabled: Optional[bool] = None


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=6, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)
