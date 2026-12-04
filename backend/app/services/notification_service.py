from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.contact import EmergencyContact
from app.models.emergency import EmergencyEvent, EmergencyLocation
from app.models.notification import Notification
from app.models.user import User
from app.services.gps_service import build_osm_url


def _contact_matches_event(contact: EmergencyContact, event_type: str) -> bool:
    if not contact.is_active:
        return False
    if event_type == "sudden_fall":
        return contact.notify_on_fall
    if event_type == "road_accident":
        return contact.notify_on_accident
    if event_type == "abnormal_movement":
        return contact.notify_on_abnormal
    return True


def dispatch_local_notifications(
    db: Session,
    event: EmergencyEvent,
    user: User,
    location: Optional[EmergencyLocation],
) -> List[Notification]:
    """Create local simulated contact alerts and dashboard/browser alert records."""
    contacts = (
        db.query(EmergencyContact)
        .filter(EmergencyContact.user_id == user.id, EmergencyContact.is_active.is_(True))
        .order_by(EmergencyContact.priority_order.asc())
        .all()
    )

    eligible_contacts = [c for c in contacts if _contact_matches_event(c, event.event_type)]

    lat = location.latitude if location else 37.7749
    lon = location.longitude if location else -122.4194
    map_link = build_osm_url(lat, lon)
    location_text = (
        f"{location.address_label} ({lat:.5f}, {lon:.5f})"
        if location
        else f"Last known coordinates ({lat:.5f}, {lon:.5f})"
    )

    event_label = event.event_type.replace("_", " ").title()
    timestamp_str = event.created_at.strftime("%Y-%m-%d %H:%M:%S UTC")

    created: List[Notification] = []

    # Always emit a local browser/dashboard notification record
    browser_notif = Notification(
        emergency_event_id=event.id,
        contact_id=None,
        user_id=user.id,
        channel="browser_push" if user.browser_notifications_enabled else "dashboard_feed",
        recipient_label=f"Rescue Console ({user.full_name})",
        title=f"ESCALATED: {event_label} Detected",
        message=(
            f"[LOCAL ALERT] {event_label} ({event.severity.upper()}) detected for {user.full_name} "
            f"at {timestamp_str}. Confidence: {event.confidence_score * 100:.1f}%. "
            f"Location: {location_text}."
        ),
        map_link=map_link,
        status="sent_local",
    )
    db.add(browser_notif)
    created.append(browser_notif)

    for contact in eligible_contacts:
        notif = Notification(
            emergency_event_id=event.id,
            contact_id=contact.id,
            user_id=user.id,
            channel="local_simulation",
            recipient_label=f"{contact.name} ({contact.relationship_label} • {contact.phone})",
            title=f"Emergency Alert: {event_label} — {user.full_name}",
            message=(
                f"[SIMULATED LOCAL DISPATCH — No external SMS carrier used] "
                f"{user.full_name} triggered a {event_label} alert at {timestamp_str}. "
                f"GPS: {location_text}. OpenStreetMap: {map_link}"
            ),
            map_link=map_link,
            status="sent_local",
        )
        db.add(notif)
        created.append(notif)

    db.commit()
    for n in created:
        db.refresh(n)
    return created
