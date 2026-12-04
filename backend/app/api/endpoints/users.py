from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.endpoints.auth import _to_user_out
from app.core.deps import get_client_ip, get_current_user
from app.core.security import hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import PasswordChangeRequest, UserOut, UserProfileUpdate, UserSettingsUpdate
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/profile", response_model=UserOut)
def get_profile(current_user: User = Depends(get_current_user)):
    return _to_user_out(current_user)


@router.put("/profile", response_model=UserOut)
def update_profile(
    payload: UserProfileUpdate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.phone is not None:
        current_user.phone = payload.phone.strip()
    if payload.medical_notes is not None:
        current_user.medical_notes = payload.medical_notes.strip()
    db.commit()
    db.refresh(current_user)
    record_audit_log(
        db,
        action="profile_updated",
        resource_type="user",
        user_id=current_user.id,
        resource_id=str(current_user.id),
        ip_address=get_client_ip(request),
        details="Updated user profile",
    )
    return _to_user_out(current_user)


@router.put("/settings", response_model=UserOut)
def update_settings(
    payload: UserSettingsUpdate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.location_privacy_mode is not None:
        current_user.location_privacy_mode = payload.location_privacy_mode
    if payload.preferred_countdown_seconds is not None:
        current_user.preferred_countdown_seconds = payload.preferred_countdown_seconds
    if payload.browser_notifications_enabled is not None:
        current_user.browser_notifications_enabled = payload.browser_notifications_enabled
    if payload.auto_escalate_enabled is not None:
        current_user.auto_escalate_enabled = payload.auto_escalate_enabled
    db.commit()
    db.refresh(current_user)
    record_audit_log(
        db,
        action="settings_updated",
        resource_type="user",
        user_id=current_user.id,
        resource_id=str(current_user.id),
        ip_address=get_client_ip(request),
        details="Updated safety & privacy settings",
    )
    return _to_user_out(current_user)


@router.post("/change-password")
def change_password(
    payload: PasswordChangeRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    record_audit_log(
        db,
        action="password_changed",
        resource_type="user",
        user_id=current_user.id,
        resource_id=str(current_user.id),
        ip_address=get_client_ip(request),
        details="User password changed",
    )
    return {"message": "Password updated successfully"}
