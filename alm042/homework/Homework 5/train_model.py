"""Train the Student Performance Prediction model.

The dataset is generated synthetically with a fixed seed so the exercise is
fully reproducible. Run this script from the Homework 5 folder:

    python train_model.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "model"

FEATURES = [
    "study_hours_per_week",
    "attendance_percent",
    "previous_score",
    "assignments_completed",
    "sleep_hours_per_night",
]

RANDOM_STATE = 42
SAMPLE_COUNT = 1000


def build_dataset() -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    """Create a realistic synthetic dataset and return features, labels and columns."""
    rng = np.random.default_rng(RANDOM_STATE)

    study_hours = np.round(rng.uniform(0, 20, SAMPLE_COUNT), 1)
    attendance = np.round(rng.uniform(40, 100, SAMPLE_COUNT), 1)
    previous_score = np.round(rng.uniform(30, 100, SAMPLE_COUNT), 1)
    assignments = rng.integers(0, 11, SAMPLE_COUNT)
    sleep_hours = np.round(rng.uniform(4, 10, SAMPLE_COUNT), 1)
    noise = rng.normal(0, 4, SAMPLE_COUNT)

    final_score = (
        5
        + 0.35 * previous_score
        + 0.25 * attendance
        + 1.2 * study_hours
        + 1.5 * assignments
        + 1.5 * (sleep_hours - 4)
        + noise
    )
    final_score = np.round(np.clip(final_score, 0, 100), 1)

    columns = {
        "study_hours_per_week": study_hours,
        "attendance_percent": attendance,
        "previous_score": previous_score,
        "assignments_completed": assignments,
        "sleep_hours_per_night": sleep_hours,
        "final_score": final_score,
    }
    features = np.column_stack([columns[name] for name in FEATURES])
    return features, final_score, columns


def save_dataset(columns: dict[str, np.ndarray]) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output = DATA_DIR / "student_performance.csv"
    fieldnames = [*FEATURES, "final_score"]

    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(fieldnames)
        for index in range(SAMPLE_COUNT):
            writer.writerow([columns[name][index] for name in fieldnames])

    return output


def train() -> dict:
    features, target, columns = build_dataset()
    dataset_path = save_dataset(columns)

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.2,
        random_state=RANDOM_STATE,
    )

    model = RandomForestRegressor(
        n_estimators=300,
        max_depth=12,
        min_samples_leaf=3,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(x_train, y_train)

    predictions = model.predict(x_test)
    metrics = {
        "model": "RandomForestRegressor",
        "features": FEATURES,
        "target": "final_score",
        "samples": SAMPLE_COUNT,
        "training_rows": int(len(x_train)),
        "test_rows": int(len(x_test)),
        "random_state": RANDOM_STATE,
        "mae": round(float(mean_absolute_error(y_test, predictions)), 3),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, predictions))), 3),
        "r2": round(float(r2_score(y_test, predictions)), 4),
        "feature_importances": {
            name: round(float(value), 4)
            for name, value in zip(FEATURES, model.feature_importances_)
        },
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODEL_DIR / "student_performance_model.pkl"
    metrics_path = MODEL_DIR / "metrics.json"

    joblib.dump(model, model_path, compress=3)
    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")

    print(f"Dataset saved to: {dataset_path}")
    print(f"Model saved to:   {model_path}")
    print(f"Metrics saved to: {metrics_path}")
    print(json.dumps(metrics, indent=2))

    return metrics


if __name__ == "__main__":
    train()
