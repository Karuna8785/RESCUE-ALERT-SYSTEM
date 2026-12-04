import random
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.emergency import EmergencyLocation
from app.models.user import User
from app.schemas.emergency import LocationCreate, LocationOut
from app.services.gps_service import get_latest_user_location, record_location, serialize_location

router = APIRouter(prefix="/gps", tags=["GPS Tracking"])


@router.get("/latest", response_model=LocationOut | None)
def get_latest_gps(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    loc = get_latest_user_location(db, current_user.id)
    if not loc:
        return None
    return serialize_location(loc, current_user, force_exact=True)


@router.get("/history", response_model=List[LocationOut])
def get_gps_history(
    limit: int = Query(default=30, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(EmergencyLocation)
    if current_user.role.name not in ("admin", "responder"):
        query = query.filter(EmergencyLocation.user_id == current_user.id)
    rows = query.order_by(EmergencyLocation.recorded_at.desc(), EmergencyLocation.id.desc()).limit(limit).all()
    return [serialize_location(loc, loc.user, force_exact=(loc.user_id == current_user.id or current_user.role.name == "admin")) for loc in rows]


@router.post("/update", response_model=LocationOut)
def update_gps(
    payload: LocationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    loc = record_location(db, current_user.id, payload)
    return serialize_location(loc, current_user, force_exact=True)


@router.post("/simulate", response_model=LocationOut)
def simulate_gps(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    latest = get_latest_user_location(db, current_user.id)
    base_lat = latest.latitude if latest else 37.7749
    base_lon = latest.longitude if latest else -122.4194

    new_lat = round(base_lat + random.uniform(-0.0025, 0.0025), 6)
    new_lon = round(base_lon + random.uniform(-0.0025, 0.0025), 6)
    payload = LocationCreate(
        latitude=new_lat,
        longitude=new_lon,
        accuracy_meters=round(random.uniform(4.5, 14.0), 1),
        speed_kmh=round(random.uniform(0.0, 52.0), 1),
        source="simulated_gps",
        address_label=f"Simulated Corridor ({new_lat:.4f}, {new_lon:.4f})",
    )
    loc = record_location(db, current_user.id, payload)
    return serialize_location(loc, current_user, force_exact=True)
