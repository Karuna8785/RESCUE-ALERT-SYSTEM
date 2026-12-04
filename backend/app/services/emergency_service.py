from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.emergency import AlertHistory, EmergencyEvent, EmergencyLocation
from app.models.ml_version import AIModelVersion
from app.models.user import User
from app.schemas.emergency import EmergencyEventOut, LocationCreate
from app.services.gps_service import get_latest_user_location, record_location, serialize_location
from app.services.notification_service import dispatch_local_notifications


ACTIVE_STATUSES = ("pending_verification", "escalated", "dispatched")


def _ensure_aware(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def record_alert_history(
    db: Session,
    event_id: int,
    previous_status: Optional[str],
    new_status: str,
    action: str,
    details: str = "",
    actor_user_id: Optional[int] = None,
) -> AlertHistory:
    item = AlertHistory(
        emergency_event_id=event_id,
        previous_status=previous_status,
        new_status=new_status,
        actor_user_id=actor_user_id,
        action=action,
        details=details,
    )
    db.add(item)
    return item


def create_emergency_event(
    db: Session,
    user: User,
    event_type: str,
    severity: str,
    confidence_score: float,
    notes: str = "",
    sensor_reading_id: Optional[int] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    address_label: str = "",
    skip_countdown: bool = False,
) -> EmergencyEvent:
    settings = get_settings()
    active_model = db.query(AIModelVersion).filter(AIModelVersion.is_active.is_(True)).order_by(AIModelVersion.id.desc()).first()

    now = datetime.now(timezone.utc)
    countdown_seconds = user.preferred_countdown_seconds or settings.VERIFICATION_COUNTDOWN_SECONDS
    initial_status = "escalated" if (skip_countdown or not user.auto_escalate_enabled) else "pending_verification"
    if skip_countdown:
        deadline = now
    else:
        deadline = now + timedelta(seconds=countdown_seconds)

    event = EmergencyEvent(
        user_id=user.id,
        event_type=event_type,
        severity=severity,
        status=initial_status,
        confidence_score=confidence_score,
        model_version_id=active_model.id if active_model else None,
        sensor_reading_id=sensor_reading_id,
        verification_deadline=deadline,
        verified_at=now if skip_countdown else None,
        notes=notes,
    )
    db.add(event)
    db.flush()

    location: Optional[EmergencyLocation] = None
    if latitude is not None and longitude is not None:
        location = EmergencyLocation(
            user_id=user.id,
            emergency_event_id=event.id,
            latitude=latitude,
            longitude=longitude,
            source="browser_gps" if address_label else "simulated_gps",
            address_label=address_label or f"Incident GPS ({latitude:.4f}, {longitude:.4f})",
        )
        db.add(location)
        db.flush()
    else:
        latest = get_latest_user_location(db, user.id)
        if latest:
            location = EmergencyLocation(
                user_id=user.id,
                emergency_event_id=event.id,
                latitude=latest.latitude,
                longitude=latest.longitude,
                accuracy_meters=latest.accuracy_meters,
                source=latest.source,
                address_label=latest.address_label,
            )
            db.add(location)
            db.flush()

    record_alert_history(
        db=db,
        event_id=event.id,
        previous_status=None,
        new_status=initial_status,
        action="emergency_detected",
        details=f"Event created ({event_type}, confidence={confidence_score:.2f}). {notes}",
        actor_user_id=user.id,
    )
    db.commit()
    db.refresh(event)

    if initial_status == "escalated":
        dispatch_local_notifications(db, event, user, location)

    return event


def escalate_emergency_event(
    db: Session,
    event: EmergencyEvent,
    actor_user_id: Optional[int] = None,
    reason: str = "Countdown expired without response — auto-escalated",
) -> EmergencyEvent:
    if event.status in ("escalated", "dispatched", "resolved", "cancelled_false_alarm"):
        return event

    prev = event.status
    event.status = "escalated"
    event.verified_at = datetime.now(timezone.utc)
    record_alert_history(
        db=db,
        event_id=event.id,
        previous_status=prev,
        new_status="escalated",
        action="auto_escalated" if actor_user_id is None else "manual_escalated",
        details=reason,
        actor_user_id=actor_user_id,
    )
    db.commit()
    db.refresh(event)

    location = (
        db.query(EmergencyLocation)
        .filter(EmergencyLocation.emergency_event_id == event.id)
        .order_by(EmergencyLocation.id.desc())
        .first()
    ) or get_latest_user_location(db, event.user_id)

    dispatch_local_notifications(db, event, event.user, location)
    db.refresh(event)
    return event


def cancel_emergency_event(
    db: Session,
    event: EmergencyEvent,
    actor_user_id: int,
    reason: str = "User confirmed false alarm",
) -> EmergencyEvent:
    if event.status in ("resolved", "cancelled_false_alarm"):
        return event

    prev = event.status
    event.status = "cancelled_false_alarm"
    event.is_false_positive = True
    event.cancelled_reason = reason
    event.verified_at = datetime.now(timezone.utc)
    record_alert_history(
        db=db,
        event_id=event.id,
        previous_status=prev,
        new_status="cancelled_false_alarm",
        action="cancelled_false_alarm",
        details=reason,
        actor_user_id=actor_user_id,
    )
    db.commit()
    db.refresh(event)
    return event


def resolve_emergency_event(
    db: Session,
    event: EmergencyEvent,
    actor_user_id: int,
    notes: str = "Assistance completed",
) -> EmergencyEvent:
    prev = event.status
    event.status = "resolved"
    event.resolved_at = datetime.now(timezone.utc)
    if notes:
        event.notes = f"{event.notes} | Resolution: {notes}".strip(" |")
    record_alert_history(
        db=db,
        event_id=event.id,
        previous_status=prev,
        new_status="resolved",
        action="resolved",
        details=notes,
        actor_user_id=actor_user_id,
    )
    db.commit()
    db.refresh(event)
    return event


def dispatch_emergency_event(
    db: Session,
    event: EmergencyEvent,
    actor_user_id: int,
    responder_unit: str,
    eta_minutes: int,
    notes: str = "Rescue unit dispatched",
) -> EmergencyEvent:
    prev = event.status
    event.status = "dispatched"
    dispatch_note = f"Unit {responder_unit} dispatched (ETA {eta_minutes} min). {notes}".strip()
    event.notes = f"{event.notes} | {dispatch_note}".strip(" |")
    record_alert_history(
        db=db,
        event_id=event.id,
        previous_status=prev,
        new_status="dispatched",
        action="dispatched",
        details=dispatch_note,
        actor_user_id=actor_user_id,
    )
    db.commit()
    db.refresh(event)
    return event


def process_expired_verifications(db: Session) -> int:
    """Escalate any pending_verification events whose deadline has elapsed."""
    now = datetime.now(timezone.utc)
    pending = (
        db.query(EmergencyEvent)
        .filter(EmergencyEvent.status == "pending_verification")
        .all()
    )
    escalated_count = 0
    for event in pending:
        deadline = _ensure_aware(event.verification_deadline)
        if deadline is not None and deadline <= now:
            escalate_emergency_event(
                db,
                event,
                actor_user_id=None,
                reason="Verification countdown elapsed with no user cancellation — automatic rescue escalation",
            )
            escalated_count += 1
    return escalated_count


def serialize_emergency_event(db: Session, event: EmergencyEvent, force_exact_location: bool = True) -> EmergencyEventOut:
    latest_loc = (
        db.query(EmergencyLocation)
        .filter(EmergencyLocation.emergency_event_id == event.id)
        .order_by(EmergencyLocation.id.desc())
        .first()
    ) or get_latest_user_location(db, event.user_id)

    loc_out = serialize_location(latest_loc, event.user, force_exact=force_exact_location) if latest_loc else None

    return EmergencyEventOut(
        id=event.id,
        user_id=event.user_id,
        user_name=event.user.full_name if event.user else "",
        user_email=event.user.email if event.user else "",
        event_type=event.event_type,
        severity=event.severity,
        status=event.status,
        confidence_score=event.confidence_score,
        is_false_positive=event.is_false_positive,
        verification_deadline=_ensure_aware(event.verification_deadline),
        verified_at=_ensure_aware(event.verified_at),
        cancelled_reason=event.cancelled_reason,
        resolved_at=_ensure_aware(event.resolved_at),
        notes=event.notes,
        created_at=_ensure_aware(event.created_at) or datetime.now(timezone.utc),
        updated_at=_ensure_aware(event.updated_at) or datetime.now(timezone.utc),
        latest_location=loc_out,
        notifications=list(event.notifications),
        history=sorted(event.history, key=lambda h: h.id),
    )
