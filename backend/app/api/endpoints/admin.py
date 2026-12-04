import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.api.endpoints.auth import _to_user_out
from app.core.deps import get_client_ip, require_roles
from app.db.session import get_db
from app.models.audit import AuditLog
from app.models.contact import EmergencyContact
from app.models.emergency import EmergencyEvent
from app.models.ml_version import AIModelVersion
from app.models.notification import Notification
from app.models.role import Role
from app.models.sensor import SensorReading
from app.models.user import User
from app.schemas.admin import AdminAnalyticsOut, AdminUserUpdate, AuditLogOut, RolePermissionsUpdate
from app.schemas.auth import RoleSummary, UserOut
from app.schemas.contact import ContactOut
from app.services.audit_service import record_audit_log
from app.services.emergency_service import ACTIVE_STATUSES

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get("/analytics", response_model=AdminAnalyticsOut)
def get_admin_analytics(
    admin_user: User = Depends(require_roles("admin", "responder")),
    db: Session = Depends(get_db),
):
    users = db.query(User).all()
    events = db.query(EmergencyEvent).all()
    total_events = len(events)
    cancelled = sum(1 for e in events if e.status == "cancelled_false_alarm")
    false_alarm_rate = round((cancelled / total_events) * 100, 1) if total_events > 0 else 0.0

    by_type = {}
    by_status = {}
    for ev in events:
        by_type[ev.event_type] = by_type.get(ev.event_type, 0) + 1
        by_status[ev.status] = by_status.get(ev.status, 0) + 1

    active_model = db.query(AIModelVersion).filter(AIModelVersion.is_active.is_(True)).order_by(AIModelVersion.id.desc()).first()

    return AdminAnalyticsOut(
        total_users=len(users),
        active_users=sum(1 for u in users if u.is_active),
        total_contacts=db.query(EmergencyContact).count(),
        total_sensor_readings=db.query(SensorReading).count(),
        total_emergencies=total_events,
        active_emergencies=sum(1 for e in events if e.status in ACTIVE_STATUSES),
        false_alarm_rate=false_alarm_rate,
        total_notifications_sent=db.query(Notification).count(),
        events_by_type=[{"name": k.replace("_", " ").title(), "value": v} for k, v in by_type.items()],
        events_by_status=[{"name": k.replace("_", " ").title(), "value": v} for k, v in by_status.items()],
        model_accuracy=active_model.accuracy if active_model else 0.0,
        model_version=active_model.version_tag if active_model else "none",
    )


@router.get("/users", response_model=List[UserOut])
def list_all_users(
    admin_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.id.asc()).all()
    return [_to_user_out(u) for u in users]


@router.patch("/users/{user_id}", response_model=UserOut)
def update_user_admin(
    user_id: int,
    payload: AdminUserUpdate,
    request: Request,
    admin_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if payload.is_active is not None:
        if user.id == admin_user.id and not payload.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate yourself")
        user.is_active = payload.is_active
    if payload.role_name is not None:
        role = db.query(Role).filter(Role.name == payload.role_name).first()
        if not role:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
        user.role_id = role.id

    db.commit()
    db.refresh(user)
    record_audit_log(
        db,
        action="admin_user_updated",
        resource_type="user",
        user_id=admin_user.id,
        resource_id=str(user.id),
        ip_address=get_client_ip(request),
        details=f"Updated user {user.email}",
    )
    return _to_user_out(user)


@router.get("/roles", response_model=List[RoleSummary])
def list_roles(
    admin_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    roles = db.query(Role).order_by(Role.id.asc()).all()
    result = []
    for r in roles:
        try:
            perms = json.loads(r.permissions or "[]")
        except json.JSONDecodeError:
            perms = []
        result.append(RoleSummary(id=r.id, name=r.name, description=r.description, permissions=perms))
    return result


@router.put("/roles/{role_id}/permissions", response_model=RoleSummary)
def update_role_permissions(
    role_id: int,
    payload: RolePermissionsUpdate,
    request: Request,
    admin_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    role.permissions = json.dumps(payload.permissions)
    db.commit()
    db.refresh(role)
    record_audit_log(
        db,
        action="role_permissions_updated",
        resource_type="role",
        user_id=admin_user.id,
        resource_id=str(role.id),
        ip_address=get_client_ip(request),
        details=f"Updated permissions for role {role.name}",
    )
    return RoleSummary(id=role.id, name=role.name, description=role.description, permissions=payload.permissions)


@router.get("/contacts", response_model=List[ContactOut])
def list_all_contacts(
    admin_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    return db.query(EmergencyContact).order_by(EmergencyContact.user_id.asc(), EmergencyContact.priority_order.asc()).all()


@router.get("/audit-logs", response_model=List[AuditLogOut])
def list_audit_logs(
    limit: int = Query(default=100, ge=1, le=500),
    admin_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit).all()
    return [
        AuditLogOut(
            id=log.id,
            user_id=log.user_id,
            user_email=log.user.email if log.user else "system",
            action=log.action,
            resource_type=log.resource_type,
            resource_id=log.resource_id,
            ip_address=log.ip_address,
            status_code=log.status_code,
            details=log.details,
            created_at=log.created_at,
        )
        for log in logs
    ]
