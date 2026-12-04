from typing import Optional
from sqlalchemy.orm import Session

from app.models.emergency import EmergencyLocation
from app.models.user import User
from app.schemas.emergency import LocationCreate, LocationOut


def build_osm_url(lat: float, lon: float) -> str:
    return f"https://www.openstreetmap.org/?mlat={lat:.6f}&mlon={lon:.6f}#map=16/{lat:.6f}/{lon:.6f}"


def serialize_location(
    loc: EmergencyLocation,
    user: Optional[User] = None,
    force_exact: bool = False,
) -> LocationOut:
    privacy = "exact"
    lat = loc.latitude
    lon = loc.longitude
    addr = loc.address_label

    if not force_exact and user is not None:
        privacy = user.location_privacy_mode or "exact"
        if privacy == "approximate":
            lat = round(lat, 2)
            lon = round(lon, 2)
            addr = f"Approximate Zone ({lat:.2f}, {lon:.2f})"
        elif privacy == "masked":
            lat = round(lat, 1)
            lon = round(lon, 1)
            addr = "Protected Location (Masked)"

    return LocationOut(
        id=loc.id,
        user_id=loc.user_id,
        emergency_event_id=loc.emergency_event_id,
        latitude=lat,
        longitude=lon,
        accuracy_meters=loc.accuracy_meters,
        speed_kmh=loc.speed_kmh,
        source=loc.source,
        address_label=addr,
        osm_url=build_osm_url(lat, lon),
        privacy_applied=privacy,
        recorded_at=loc.recorded_at,
    )


def record_location(
    db: Session,
    user_id: int,
    payload: LocationCreate,
) -> EmergencyLocation:
    label = payload.address_label.strip() or f"Lat {payload.latitude:.4f}, Lon {payload.longitude:.4f}"
    loc = EmergencyLocation(
        user_id=user_id,
        emergency_event_id=payload.emergency_event_id,
        latitude=payload.latitude,
        longitude=payload.longitude,
        accuracy_meters=payload.accuracy_meters,
        speed_kmh=payload.speed_kmh,
        source=payload.source,
        address_label=label,
    )
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc


def get_latest_user_location(db: Session, user_id: int) -> Optional[EmergencyLocation]:
    return (
        db.query(EmergencyLocation)
        .filter(EmergencyLocation.user_id == user_id)
        .order_by(EmergencyLocation.recorded_at.desc(), EmergencyLocation.id.desc())
        .first()
    )
