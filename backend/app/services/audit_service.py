from typing import Optional
from sqlalchemy.orm import Session

from app.models.audit import AuditLog


def record_audit_log(
    db: Session,
    action: str,
    resource_type: str,
    user_id: Optional[int] = None,
    resource_id: Optional[str] = None,
    ip_address: str = "127.0.0.1",
    user_agent: str = "",
    status_code: int = 200,
    details: str = "",
) -> AuditLog:
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        ip_address=ip_address[:64],
        user_agent=user_agent[:255],
        status_code=status_code,
        details=details,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
