from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.deps import get_client_ip, get_current_user
from app.db.session import get_db
from app.models.contact import EmergencyContact
from app.models.user import User
from app.schemas.contact import ContactCreate, ContactOut, ContactUpdate
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/contacts", tags=["Emergency Contacts"])


@router.get("", response_model=List[ContactOut])
def list_contacts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(EmergencyContact)
        .filter(EmergencyContact.user_id == current_user.id)
        .order_by(EmergencyContact.priority_order.asc(), EmergencyContact.id.asc())
        .all()
    )


@router.post("", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact(
    payload: ContactCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    contact = EmergencyContact(
        user_id=current_user.id,
        name=payload.name.strip(),
        relationship_label=payload.relationship_label.strip(),
        phone=payload.phone.strip(),
        email=payload.email.strip(),
        priority_order=payload.priority_order,
        is_active=payload.is_active,
        notify_on_fall=payload.notify_on_fall,
        notify_on_accident=payload.notify_on_accident,
        notify_on_abnormal=payload.notify_on_abnormal,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    record_audit_log(
        db,
        action="contact_created",
        resource_type="emergency_contact",
        user_id=current_user.id,
        resource_id=str(contact.id),
        ip_address=get_client_ip(request),
        status_code=201,
        details=f"Added contact {contact.name}",
    )
    return contact


@router.put("/{contact_id}", response_model=ContactOut)
def update_contact(
    contact_id: int,
    payload: ContactUpdate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    contact = db.query(EmergencyContact).filter(EmergencyContact.id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    if contact.user_id != current_user.id and current_user.role.name != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this contact")

    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(contact, field, val.strip() if isinstance(val, str) else val)

    db.commit()
    db.refresh(contact)
    record_audit_log(
        db,
        action="contact_updated",
        resource_type="emergency_contact",
        user_id=current_user.id,
        resource_id=str(contact.id),
        ip_address=get_client_ip(request),
        details=f"Updated contact {contact.name}",
    )
    return contact


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(
    contact_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    contact = db.query(EmergencyContact).filter(EmergencyContact.id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    if contact.user_id != current_user.id and current_user.role.name != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this contact")

    db.delete(contact)
    db.commit()
    record_audit_log(
        db,
        action="contact_deleted",
        resource_type="emergency_contact",
        user_id=current_user.id,
        resource_id=str(contact_id),
        ip_address=get_client_ip(request),
        status_code=204,
        details=f"Deleted contact {contact_id}",
    )
