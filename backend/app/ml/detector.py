from pathlib import Path
from typing import Any, Dict, Optional

import joblib

from app.core.config import get_settings
from app.ml.preprocessing import compute_kinematics, extract_feature_vector
from app.ml.trainer import train_emergency_model


SEVERITY_MAP = {
    "road_accident": "critical",
    "sudden_fall": "high",
    "abnormal_movement": "medium",
    "normal": "low",
}


class EmergencyDetector:
    """Loads the local Scikit-learn model and performs real-time sensor classification."""

    def __init__(self, artifact_path: Optional[Path] = None) -> None:
        settings = get_settings()
        self.artifact_path = artifact_path or (settings.MODEL_ARTIFACT_DIR / "latest_model.joblib")
        self._bundle: Optional[Dict[str, Any]] = None

    def ensure_loaded(self) -> Dict[str, Any]:
        if self._bundle is None:
            if not self.artifact_path.exists():
                train_emergency_model(artifact_dir=self.artifact_path.parent)
            self._bundle = joblib.load(self.artifact_path)
        return self._bundle

    def reload(self) -> Dict[str, Any]:
        self._bundle = joblib.load(self.artifact_path)
        return self._bundle

    def predict(
        self,
        accel_x: float,
        accel_y: float,
        accel_z: float,
        gyro_x: float,
        gyro_y: float,
        gyro_z: float,
        heart_rate_bpm: Optional[float] = None,
        spo2_percent: Optional[float] = None,
    ) -> Dict[str, Any]:
        bundle = self.ensure_loaded()
        pipeline = bundle["pipeline"]
        classes = bundle["classes"]

        features = extract_feature_vector(
            accel_x=accel_x,
            accel_y=accel_y,
            accel_z=accel_z,
            gyro_x=gyro_x,
            gyro_y=gyro_y,
            gyro_z=gyro_z,
            heart_rate_bpm=heart_rate_bpm,
            spo2_percent=spo2_percent,
        ).reshape(1, -1)

        probs = pipeline.predict_proba(features)[0]
        prob_map = {str(cls): round(float(prob), 4) for cls, prob in zip(classes, probs)}
        predicted_label = max(prob_map, key=prob_map.get)
        confidence = prob_map[predicted_label]

        accel_mag, gyro_mag = compute_kinematics(accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z)

        # False-positive suppression: require meaningful physical signal + confidence threshold
        is_emergency = predicted_label != "normal"
        false_positive_risk = False
        if is_emergency and confidence < 0.62:
            false_positive_risk = True
        if is_emergency and abs(accel_mag - 9.81) < 2.2 and gyro_mag < 35.0:
            false_positive_risk = True
            predicted_label = "normal"
            confidence = prob_map.get("normal", confidence)
            is_emergency = False

        return {
            "predicted_label": predicted_label,
            "is_emergency": is_emergency,
            "confidence_score": round(confidence, 4),
            "severity": SEVERITY_MAP.get(predicted_label, "low"),
            "false_positive_risk": false_positive_risk,
            "probabilities": prob_map,
            "accel_magnitude": accel_mag,
            "gyro_magnitude": gyro_mag,
            "model_version": bundle["version_tag"],
        }


_detector_instance: Optional[EmergencyDetector] = None


def get_detector() -> EmergencyDetector:
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = EmergencyDetector()
    return _detector_instance
