from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.deps import get_client_ip, get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.role import Role
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _to_user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        role_name=user.role.name if user.role else "user",
        is_active=user.is_active,
        location_privacy_mode=user.location_privacy_mode,
        preferred_countdown_seconds=user.preferred_countdown_seconds,
        browser_notifications_enabled=user.browser_notifications_enabled,
        auto_escalate_enabled=user.auto_escalate_enabled,
        medical_notes=user.medical_notes,
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")

    user_role = db.query(Role).filter(Role.name == "user").first()
    if not user_role:
        user_role = Role(name="user", description="Standard user", permissions='["sensors:write"]')
        db.add(user_role)
        db.flush()

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        phone=payload.phone.strip(),
        role_id=user_role.id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=str(user.id), extra_claims={"role": user.role.name})
    record_audit_log(
        db,
        action="user_registered",
        resource_type="user",
        user_id=user.id,
        resource_id=str(user.id),
        ip_address=get_client_ip(request),
        status_code=201,
        details=f"Registered {user.email}",
    )
    return TokenResponse(access_token=token, user=_to_user_out(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        record_audit_log(
            db,
            action="login_failed",
            resource_type="auth",
            ip_address=get_client_ip(request),
            status_code=401,
            details=f"Failed login for {payload.email.lower()}",
        )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

    token = create_access_token(subject=str(user.id), extra_claims={"role": user.role.name})
    record_audit_log(
        db,
        action="user_login",
        resource_type="auth",
        user_id=user.id,
        resource_id=str(user.id),
        ip_address=get_client_ip(request),
        status_code=200,
        details=f"Logged in {user.email}",
    )
    return TokenResponse(access_token=token, user=_to_user_out(user))


@router.post("/logout")
def logout(request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    record_audit_log(
        db,
        action="user_logout",
        resource_type="auth",
        user_id=current_user.id,
        resource_id=str(current_user.id),
        ip_address=get_client_ip(request),
        status_code=200,
        details="User logged out",
    )
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return _to_user_out(current_user)
