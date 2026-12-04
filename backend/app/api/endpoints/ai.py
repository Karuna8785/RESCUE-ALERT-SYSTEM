from typing import List
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.deps import get_client_ip, get_current_user
from app.db.session import get_db
from app.ml.benchmark import run_model_benchmark
from app.ml.detector import get_detector
from app.ml.trainer import train_emergency_model
from app.models.emergency import EmergencyEvent
from app.models.ml_version import AIModelVersion
from app.models.user import User
from app.schemas.emergency import EmergencyEventOut
from app.schemas.sensor import AIModelVersionOut, AIPredictionOut, SensorReadingCreate
from app.services.audit_service import record_audit_log
from app.services.emergency_service import serialize_emergency_event

router = APIRouter(prefix="/ai", tags=["AI Emergency Detection"])


@router.post("/predict", response_model=AIPredictionOut)
def predict_only(payload: SensorReadingCreate, current_user: User = Depends(get_current_user)):
    result = get_detector().predict(
        accel_x=payload.accel_x,
        accel_y=payload.accel_y,
        accel_z=payload.accel_z,
        gyro_x=payload.gyro_x,
        gyro_y=payload.gyro_y,
        gyro_z=payload.gyro_z,
        heart_rate_bpm=payload.heart_rate_bpm,
        spo2_percent=payload.spo2_percent,
    )
    return AIPredictionOut(**result)


@router.post("/train", response_model=AIModelVersionOut)
def retrain_model(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    metrics = train_emergency_model()
    db.query(AIModelVersion).update({AIModelVersion.is_active: False})
    version = AIModelVersion(
        version_tag=metrics["version_tag"],
        algorithm=metrics["algorithm"],
        accuracy=metrics["accuracy"],
        f1_score=metrics["f1_score"],
        precision_score=metrics["precision_score"],
        recall_score=metrics["recall_score"],
        training_samples=metrics["training_samples"],
        feature_names=metrics["feature_names"],
        artifact_path=metrics["artifact_path"],
        is_active=True,
    )
    db.add(version)
    db.commit()
    db.refresh(version)
    get_detector().reload()

    record_audit_log(
        db,
        action="ai_model_retrained",
        resource_type="ai_model_version",
        user_id=current_user.id,
        resource_id=version.version_tag,
        ip_address=get_client_ip(request),
        details=f"Retrained model {version.version_tag} (acc={version.accuracy})",
    )
    return version


@router.get("/models", response_model=List[AIModelVersionOut])
def list_models(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AIModelVersion).order_by(AIModelVersion.id.desc()).all()


@router.get("/predictions", response_model=List[EmergencyEventOut])
def prediction_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(EmergencyEvent)
    if current_user.role.name not in ("admin", "responder"):
        query = query.filter(EmergencyEvent.user_id == current_user.id)
    events = query.order_by(EmergencyEvent.created_at.desc()).limit(50).all()
    return [serialize_emergency_event(db, ev) for ev in events]


@router.get("/benchmark")
def benchmark_models(current_user: User = Depends(get_current_user)):
    return run_model_benchmark(samples_per_class=160)
