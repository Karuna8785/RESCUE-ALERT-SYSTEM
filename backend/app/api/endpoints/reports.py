from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.emergency import EmergencyEvent
from app.models.user import User
from app.schemas.emergency import EmergencyEventOut
from app.services.emergency_service import serialize_emergency_event
from app.services.report_service import export_emergencies_csv, export_emergencies_pdf

router = APIRouter(prefix="/reports", tags=["Analytics & Reports"])


def _query_filtered_events(
    db: Session,
    current_user: User,
    search: Optional[str],
    event_type: Optional[str],
    status_filter: Optional[str],
    date_from: Optional[str],
    date_to: Optional[str],
) -> List[EmergencyEvent]:
    query = db.query(EmergencyEvent)
    if current_user.role.name not in ("admin", "responder"):
        query = query.filter(EmergencyEvent.user_id == current_user.id)
    if event_type:
        query = query.filter(EmergencyEvent.event_type == event_type)
    if status_filter:
        query = query.filter(EmergencyEvent.status == status_filter)
    if date_from:
        try:
            dt_from = datetime.fromisoformat(date_from).replace(tzinfo=timezone.utc)
            query = query.filter(EmergencyEvent.created_at >= dt_from)
        except ValueError:
            pass
    if date_to:
        try:
            dt_to = datetime.fromisoformat(date_to).replace(hour=23, minute=59, second=59, tzinfo=timezone.utc)
            query = query.filter(EmergencyEvent.created_at <= dt_to)
        except ValueError:
            pass

    events = query.order_by(EmergencyEvent.created_at.desc()).all()
    if search:
        q = search.strip().lower()
        events = [
            ev
            for ev in events
            if q in ev.event_type.lower()
            or q in ev.status.lower()
            or q in ev.notes.lower()
            or (ev.user and (q in ev.user.full_name.lower() or q in ev.user.email.lower()))
        ]
    return events


@router.get("/emergencies", response_model=List[EmergencyEventOut])
def search_reports(
    search: Optional[str] = Query(default=None),
    event_type: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None),
    date_from: Optional[str] = Query(default=None),
    date_to: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    events = _query_filtered_events(db, current_user, search, event_type, status_filter, date_from, date_to)
    return [serialize_emergency_event(db, ev) for ev in events]


@router.get("/export/csv")
def download_csv_report(
    search: Optional[str] = Query(default=None),
    event_type: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None),
    date_from: Optional[str] = Query(default=None),
    date_to: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    events = _query_filtered_events(db, current_user, search, event_type, status_filter, date_from, date_to)
    csv_text = export_emergencies_csv(events)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="aegispulse_emergency_report.csv"'},
    )


@router.get("/export/pdf")
def download_pdf_report(
    search: Optional[str] = Query(default=None),
    event_type: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None),
    date_from: Optional[str] = Query(default=None),
    date_to: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    events = _query_filtered_events(db, current_user, search, event_type, status_filter, date_from, date_to)
    pdf_bytes = export_emergencies_pdf(events)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="aegispulse_emergency_report.pdf"'},
    )
