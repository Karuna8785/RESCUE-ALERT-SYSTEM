import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.core.config import get_settings
from app.ml.preprocessing import FEATURE_NAMES, extract_feature_matrix
from app.ml.simulator import generate_training_dataset


def train_emergency_model(
    samples_per_class: int = 600,
    n_estimators: int = 120,
    random_state: int = 42,
    artifact_dir: Path | None = None,
) -> Dict[str, Any]:
    """Train a local Scikit-learn RandomForest emergency classifier and persist it."""
    settings = get_settings()
    target_dir = artifact_dir or settings.MODEL_ARTIFACT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    raw_rows, labels = generate_training_dataset(samples_per_class=samples_per_class, seed=random_state)
    X = extract_feature_matrix(raw_rows)
    y = labels

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=random_state, stratify=y
    )

    pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=n_estimators,
                    max_depth=12,
                    min_samples_leaf=2,
                    random_state=random_state,
                    n_jobs=1,
                ),
            ),
        ]
    )
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    accuracy = float(accuracy_score(y_test, y_pred))
    f1 = float(f1_score(y_test, y_pred, average="weighted"))
    precision = float(precision_score(y_test, y_pred, average="weighted"))
    recall = float(recall_score(y_test, y_pred, average="weighted"))

    version_tag = f"rf-v{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    artifact_path = target_dir / f"{version_tag}.joblib"
    latest_path = target_dir / "latest_model.joblib"

    payload = {
        "version_tag": version_tag,
        "algorithm": "StandardScaler + RandomForestClassifier (Scikit-learn)",
        "feature_names": FEATURE_NAMES,
        "classes": list(pipeline.classes_),
        "pipeline": pipeline,
        "metrics": {
            "accuracy": round(accuracy, 4),
            "f1_score": round(f1, 4),
            "precision_score": round(precision, 4),
            "recall_score": round(recall, 4),
            "training_samples": int(len(X)),
        },
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }

    joblib.dump(payload, artifact_path)
    joblib.dump(payload, latest_path)

    return {
        "version_tag": version_tag,
        "algorithm": payload["algorithm"],
        "accuracy": payload["metrics"]["accuracy"],
        "f1_score": payload["metrics"]["f1_score"],
        "precision_score": payload["metrics"]["precision_score"],
        "recall_score": payload["metrics"]["recall_score"],
        "training_samples": payload["metrics"]["training_samples"],
        "feature_names": json.dumps(FEATURE_NAMES),
        "artifact_path": str(latest_path),
    }
