"""Train the Student Performance Prediction model.

The dataset is synthetic and generated deterministically. It contains four
input features and one target (final_score on a 0-100 scale). Run:

    python train.py
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "student_performance.csv"
MODEL_PATH = BASE_DIR / "model" / "student_performance_model.joblib"
METRICS_PATH = BASE_DIR / "model" / "metrics.json"

FEATURES = [
    "study_hours_per_week",
    "attendance_percent",
    "previous_exam_score",
    "sleep_hours_per_night",
]

FEATURE_LABELS = {
    "study_hours_per_week": "Study hours / week",
    "attendance_percent": "Attendance rate",
    "previous_exam_score": "Previous exam score",
    "sleep_hours_per_night": "Sleep hours / night",
}

TARGET = "final_score"
RANDOM_STATE = 42
N_SAMPLES = 1200


def generate_dataset(n_samples: int = N_SAMPLES, seed: int = RANDOM_STATE) -> dict[str, np.ndarray]:
    """Generate a realistic synthetic dataset with a known signal plus noise."""
    rng = np.random.default_rng(seed)

    study_hours = np.clip(rng.normal(14.0, 5.5, n_samples), 1.0, 32.0)
    attendance = np.clip(rng.normal(82.0, 10.0, n_samples), 45.0, 100.0)
    previous_score = np.clip(rng.normal(68.0, 11.0, n_samples), 30.0, 98.0)
    sleep_hours = np.clip(rng.normal(6.8, 1.1, n_samples), 4.0, 10.0)

    # Base signal: prior performance matters most, followed by study time,
    # attendance, and sleep. Normal noise keeps the task non-trivial.
    final_score = (
        0.38 * previous_score
        + 1.20 * study_hours
        + 0.22 * attendance
        + 1.40 * sleep_hours
        + rng.normal(0.0, 3.2, n_samples)
    )
    final_score = np.clip(final_score, 35.0, 100.0)

    return {
        "study_hours_per_week": np.round(study_hours, 1),
        "attendance_percent": np.round(attendance, 1),
        "previous_exam_score": np.round(previous_score, 1),
        "sleep_hours_per_night": np.round(sleep_hours, 1),
        TARGET: np.round(final_score, 1),
    }


def write_csv(dataset: dict[str, np.ndarray], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = len(dataset[TARGET])
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(FEATURES + [TARGET])
        for index in range(rows):
            writer.writerow(
                [f"{dataset[column][index]:.1f}" for column in FEATURES]
                + [f"{dataset[TARGET][index]:.1f}"]
            )


def main() -> None:
    dataset = generate_dataset()
    write_csv(dataset, DATA_PATH)

    x = np.column_stack([dataset[feature] for feature in FEATURES])
    y = dataset[TARGET]

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=RANDOM_STATE
    )

    model = RandomForestRegressor(
        n_estimators=300,
        max_depth=9,
        min_samples_leaf=3,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(x_train, y_train)

    predictions = np.clip(model.predict(x_test), 0.0, 100.0)
    rmse = float(np.sqrt(mean_squared_error(y_test, predictions)))

    metrics = {
        "model_type": "RandomForestRegressor",
        "target": TARGET,
        "target_label": "Final score",
        "features": FEATURES,
        "feature_labels": FEATURE_LABELS,
        "feature_limits": {
            "study_hours_per_week": {"min": 0, "max": 40, "step": 0.5, "unit": "hours"},
            "attendance_percent": {"min": 0, "max": 100, "step": 1, "unit": "%"},
            "previous_exam_score": {"min": 0, "max": 100, "step": 1, "unit": "points"},
            "sleep_hours_per_night": {"min": 0, "max": 12, "step": 0.25, "unit": "hours"},
        },
        "dataset": {
            "source": "Synthetic data generated with a fixed random seed",
            "rows": int(len(y)),
            "train_rows": int(len(y_train)),
            "test_rows": int(len(y_test)),
            "test_size": 0.2,
            "random_state": RANDOM_STATE,
        },
        "test_metrics": {
            "r2": round(float(r2_score(y_test, predictions)), 4),
            "mae": round(float(mean_absolute_error(y_test, predictions)), 4),
            "rmse": round(rmse, 4),
        },
        "feature_importance": {
            FEATURE_LABELS[feature]: round(float(importance), 4)
            for feature, importance in zip(FEATURES, model.feature_importances_)
        },
        "trained_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scikit_learn_version": __import__("sklearn").__version__,
        "numpy_version": np.__version__,
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "features": FEATURES,
            "target": TARGET,
        },
        MODEL_PATH,
    )
    METRICS_PATH.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")

    print("Student Performance Prediction model trained successfully.")
    print(f"  Dataset : {len(y)} rows -> {len(y_train)} train / {len(y_test)} test")
    print(f"  Model   : RandomForestRegressor (300 trees)")
    print(f"  R2      : {metrics['test_metrics']['r2']}")
    print(f"  MAE     : {metrics['test_metrics']['mae']} points")
    print(f"  RMSE    : {metrics['test_metrics']['rmse']} points")
    print(f"  Data    : {DATA_PATH.relative_to(BASE_DIR)}")
    print(f"  Model   : {MODEL_PATH.relative_to(BASE_DIR)}")
    print(f"  Metrics : {METRICS_PATH.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
