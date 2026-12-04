from typing import Any, Dict, List

from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.ml.preprocessing import extract_feature_matrix
from app.ml.simulator import SCENARIOS, generate_training_dataset


def run_model_benchmark(samples_per_class: int = 200, random_state: int = 42) -> Dict[str, Any]:
    """Benchmark multiple local Scikit-learn classifiers on simulated MPU6050/MAX30102 telemetry."""
    raw_rows, labels = generate_training_dataset(samples_per_class=samples_per_class, seed=random_state)
    X = extract_feature_matrix(raw_rows)
    X_train, X_test, y_train, y_test = train_test_split(
        X, labels, test_size=0.25, random_state=random_state, stratify=labels
    )

    candidates = [
        ("RandomForestClassifier", RandomForestClassifier(n_estimators=80, max_depth=12, random_state=random_state, n_jobs=1)),
        ("ExtraTreesClassifier", ExtraTreesClassifier(n_estimators=80, max_depth=12, random_state=random_state, n_jobs=1)),
        ("GradientBoostingClassifier", GradientBoostingClassifier(n_estimators=60, random_state=random_state)),
    ]

    results: List[Dict[str, Any]] = []
    label_order = list(SCENARIOS)

    for name, estimator in candidates:
        pipe = Pipeline([("scaler", StandardScaler()), ("classifier", estimator)])
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        cm = confusion_matrix(y_test, preds, labels=label_order)
        results.append(
            {
                "model_name": name,
                "accuracy": round(float(accuracy_score(y_test, preds)), 4),
                "f1_weighted": round(float(f1_score(y_test, preds, average="weighted")), 4),
                "confusion_matrix": cm.tolist(),
            }
        )

    results.sort(key=lambda r: r["f1_weighted"], reverse=True)
    return {
        "labels": label_order,
        "test_samples": int(len(y_test)),
        "best_model": results[0]["model_name"],
        "models": results,
    }
