from collections import defaultdict
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.core.deps import get_client_ip, get_current_user, require_roles
from app.db.session import get_db
from app.models.emergency import EmergencyEvent
from app.models.ml_version import AIModelVersion
from app.models.user import User
from app.schemas.emergency import (
    DashboardSummaryOut,
    EmergencyCancelRequest,
    EmergencyCreateRequest,
    EmergencyDispatchRequest,
    EmergencyEventOut,
    EmergencyResolveRequest,
)
from app.services.audit_service import record_audit_log
from app.services.emergency_service import (
    ACTIVE_STATUSES,
    cancel_emergency_event,
    create_emergency_event,
    dispatch_emergency_event,
    escalate_emergency_event,
    process_expired_verifications,
    resolve_emergency_event,
    serialize_emergency_event,
)
from app.services.gps_service import get_latest_user_location, serialize_location

router = APIRouter(prefix="/emergencies", tags=["Emergencies"])


def _check_event_access(event: EmergencyEvent, current_user: User) -> None:
    if event.user_id != current_user.id and current_user.role.name not in ("admin", "responder"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this emergency event")


@router.get("/dashboard", response_model=DashboardSummaryOut)
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    process_expired_verifications(db)

    query = db.query(EmergencyEvent)
    if current_user.role.name not in ("admin", "responder"):
        query = query.filter(EmergencyEvent.user_id == current_user.id)

    events = query.order_by(EmergencyEvent.created_at.desc()).all()
    total = len(events)
    active = sum(1 for e in events if e.status in ACTIVE_STATUSES)
    resolved = sum(1 for e in events if e.status == "resolved")
    cancelled = sum(1 for e in events if e.status == "cancelled_false_alarm")
    falls = sum(1 for e in events if e.event_type == "sudden_fall")
    accidents = sum(1 for e in events if e.event_type == "road_accident")
    abnormal = sum(1 for e in events if e.event_type == "abnormal_movement")

    day_counts = defaultdict(lambda: {"date": "", "falls": 0, "accidents": 0, "abnormal": 0})
    for ev in events:
        day_str = ev.created_at.strftime("%Y-%m-%d")
        bucket = day_counts[day_str]
        bucket["date"] = day_str
        if ev.event_type == "sudden_fall":
            bucket["falls"] += 1
        elif ev.event_type == "road_accident":
            bucket["accidents"] += 1
        elif ev.event_type == "abnormal_movement":
            bucket["abnormal"] += 1

    daily_trend = sorted(day_counts.values(), key=lambda x: x["date"])[-10:]
    category_breakdown = [
        {"name": "Sudden Fall", "value": falls},
        {"name": "Road Accident", "value": accidents},
        {"name": "Abnormal Movement", "value": abnormal},
    ]

    latest_loc = get_latest_user_location(db, current_user.id)
    loc_out = serialize_location(latest_loc, current_user, force_exact=True) if latest_loc else None

    active_model = db.query(AIModelVersion).filter(AIModelVersion.is_active.is_(True)).order_by(AIModelVersion.id.desc()).first()

    return DashboardSummaryOut(
        total_emergencies=total,
        active_emergencies=active,
        resolved_emergencies=resolved,
        cancelled_emergencies=cancelled,
        fall_detection_count=falls,
        accident_detection_count=accidents,
        abnormal_movement_count=abnormal,
        recent_alerts=[serialize_emergency_event(db, ev) for ev in events[:12]],
        latest_location=loc_out,
        daily_trend=daily_trend,
        category_breakdown=category_breakdown,
        active_model_version=active_model.version_tag if active_model else "rf-bootstrap",
    )


@router.get("", response_model=List[EmergencyEventOut])
def list_emergencies(
    status_filter: Optional[str] = Query(default=None),
    event_type: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    process_expired_verifications(db)
    query = db.query(EmergencyEvent)
    if current_user.role.name not in ("admin", "responder"):
        query = query.filter(EmergencyEvent.user_id == current_user.id)
    if status_filter:
        query = query.filter(EmergencyEvent.status == status_filter)
    if event_type:
        query = query.filter(EmergencyEvent.event_type == event_type)
    events = query.order_by(EmergencyEvent.created_at.desc(), EmergencyEvent.id.desc()).limit(limit).all()
    return [serialize_emergency_event(db, ev) for ev in events]


@router.post("", response_model=EmergencyEventOut, status_code=status.HTTP_201_CREATED)
def trigger_emergency(
    payload: EmergencyCreateRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = create_emergency_event(
        db=db,
        user=current_user,
        event_type=payload.event_type,
        severity=payload.severity,
        confidence_score=payload.confidence_score,
        notes=payload.notes,
        latitude=payload.latitude,
        longitude=payload.longitude,
        address_label=payload.address_label,
        skip_countdown=payload.skip_countdown,
    )
    record_audit_log(
        db,
        action="emergency_triggered",
        resource_type="emergency_event",
        user_id=current_user.id,
        resource_id=str(event.id),
        ip_address=get_client_ip(request),
        status_code=201,
        details=f"Triggered {event.event_type} ({event.status})",
    )
    return serialize_emergency_event(db, event)


@router.get("/{event_id}", response_model=EmergencyEventOut)
def get_emergency(
    event_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    process_expired_verifications(db)
    event = db.query(EmergencyEvent).filter(EmergencyEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency event not found")
    _check_event_access(event, current_user)
    return serialize_emergency_event(db, event)


@router.post("/{event_id}/cancel", response_model=EmergencyEventOut)
def cancel_emergency(
    event_id: int,
    payload: EmergencyCancelRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = db.query(EmergencyEvent).filter(EmergencyEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency event not found")
    _check_event_access(event, current_user)
    updated = cancel_emergency_event(db, event, current_user.id, payload.reason)
    record_audit_log(
        db,
        action="emergency_cancelled",
        resource_type="emergency_event",
        user_id=current_user.id,
        resource_id=str(event.id),
        ip_address=get_client_ip(request),
        details=payload.reason,
    )
    return serialize_emergency_event(db, updated)


@router.post("/{event_id}/escalate", response_model=EmergencyEventOut)
def escalate_emergency(
    event_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = db.query(EmergencyEvent).filter(EmergencyEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency event not found")
    _check_event_access(event, current_user)
    updated = escalate_emergency_event(
        db,
        event,
        actor_user_id=current_user.id,
        reason="Escalated for rescue dispatch",
    )
    record_audit_log(
        db,
        action="emergency_escalated",
        resource_type="emergency_event",
        user_id=current_user.id,
        resource_id=str(event.id),
        ip_address=get_client_ip(request),
        details="Emergency escalated and contacts notified",
    )
    return serialize_emergency_event(db, updated)


@router.post("/{event_id}/dispatch", response_model=EmergencyEventOut)
def dispatch_emergency(
    event_id: int,
    payload: EmergencyDispatchRequest,
    request: Request,
    responder_user: User = Depends(require_roles("admin", "responder")),
    db: Session = Depends(get_db),
):
    event = db.query(EmergencyEvent).filter(EmergencyEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency event not found")
    updated = dispatch_emergency_event(
        db,
        event,
        actor_user_id=responder_user.id,
        responder_unit=payload.responder_unit,
        eta_minutes=payload.eta_minutes,
        notes=payload.notes,
    )
    record_audit_log(
        db,
        action="emergency_dispatched",
        resource_type="emergency_event",
        user_id=responder_user.id,
        resource_id=str(event.id),
        ip_address=get_client_ip(request),
        details=f"Dispatched {payload.responder_unit} (ETA {payload.eta_minutes} min)",
    )
    return serialize_emergency_event(db, updated)


@router.post("/{event_id}/resolve", response_model=EmergencyEventOut)
def resolve_emergency(
    event_id: int,
    payload: EmergencyResolveRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = db.query(EmergencyEvent).filter(EmergencyEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency event not found")
    _check_event_access(event, current_user)
    updated = resolve_emergency_event(db, event, current_user.id, payload.notes)
    record_audit_log(
        db,
        action="emergency_resolved",
        resource_type="emergency_event",
        user_id=current_user.id,
        resource_id=str(event.id),
        ip_address=get_client_ip(request),
        details=payload.notes,
    )
    return serialize_emergency_event(db, updated)
