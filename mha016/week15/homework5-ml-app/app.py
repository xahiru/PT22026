"""Homework 5 - Student Performance Prediction web app.

Flask serves a small browser interface and a JSON prediction API backed by a
scikit-learn Random Forest model trained by train.py.
"""

import json
import math
import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = Path(
    os.environ.get(
        "MODEL_PATH", BASE_DIR / "model" / "student_performance_model.joblib"
    )
)
METRICS_PATH = BASE_DIR / "model" / "metrics.json"

# Keep this order identical to FEATURES in train.py.
FEATURES = [
    {
        "name": "study_hours_per_week",
        "label": "Study hours per week",
        "unit": "h / week",
        "min": 0,
        "max": 40,
        "step": 0.5,
        "default": 14,
        "help": "Focused study time outside class.",
    },
    {
        "name": "attendance_rate",
        "label": "Class attendance",
        "unit": "%",
        "min": 40,
        "max": 100,
        "step": 1,
        "default": 88,
        "help": "Share of classes attended, from 40 to 100.",
    },
    {
        "name": "previous_score",
        "label": "Previous exam score",
        "unit": "/ 100",
        "min": 35,
        "max": 100,
        "step": 1,
        "default": 72,
        "help": "Most recent result in a related course.",
    },
    {
        "name": "assignments_completed",
        "label": "Assignments completed",
        "unit": "%",
        "min": 20,
        "max": 100,
        "step": 1,
        "default": 85,
        "help": "Percentage of assignments handed in.",
    },
    {
        "name": "sleep_hours_per_night",
        "label": "Sleep per night",
        "unit": "h",
        "min": 3.5,
        "max": 10.5,
        "step": 0.5,
        "default": 7.5,
        "help": "Average sleep on a normal night.",
    },
    {
        "name": "extracurricular_hours_per_week",
        "label": "Extracurricular hours",
        "unit": "h / week",
        "min": 0,
        "max": 16,
        "step": 0.5,
        "default": 4,
        "help": "Sports, clubs, jobs and other activities.",
    },
]
FEATURE_NAMES = [feature["name"] for feature in FEATURES]

app = Flask(__name__)

if not MODEL_PATH.exists():
    raise RuntimeError(
        f"Model file not found at {MODEL_PATH}. Run `python train.py` first."
    )

MODEL = joblib.load(MODEL_PATH)

try:
    METRICS = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError):
    METRICS = {}


def grade_for(score: float) -> str:
    """Convert a numeric score to a simple letter grade."""
    if score >= 90:
        return "A+"
    if score >= 85:
        return "A"
    if score >= 80:
        return "A-"
    if score >= 75:
        return "B+"
    if score >= 70:
        return "B"
    if score >= 65:
        return "B-"
    if score >= 60:
        return "C+"
    if score >= 55:
        return "C"
    if score >= 50:
        return "D"
    return "F"


def band_for(score: float) -> dict:
    """Map a prediction to an informal support band for the dashboard."""
    if score >= 75:
        return {"label": "On track", "level": "good"}
    if score >= 60:
        return {"label": "Needs support", "level": "warn"}
    return {"label": "At risk", "level": "danger"}


def parse_inputs(raw: dict) -> tuple[list[float], dict]:
    """Validate and convert the submitted values."""
    values: list[float] = []
    errors: dict[str, str] = {}

    for feature in FEATURES:
        name = feature["name"]
        value = raw.get(name)
        if value is None or (isinstance(value, str) and value.strip() == ""):
            errors[name] = "This field is required."
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            errors[name] = "Please enter a number."
            continue
        if not math.isfinite(number):
            errors[name] = "Please enter a finite number."
            continue
        if number < feature["min"] or number > feature["max"]:
            errors[name] = (
                f"Enter a value between {feature['min']} and {feature['max']}."
            )
            continue
        values.append(number)

    return values, errors


@app.get("/")
def index():
    return render_template(
        "index.html",
        features=FEATURES,
        metrics=METRICS.get("random_forest_test_metrics", {}),
        baseline=METRICS.get("linear_baseline_test_metrics", {}),
        dataset=METRICS.get("dataset", {}),
        model_name=METRICS.get("model_name", "Random Forest Regressor"),
    )


@app.post("/api/predict")
def predict():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        payload = request.form.to_dict()

    values, errors = parse_inputs(payload)
    if errors:
        return jsonify({"error": "Validation failed", "errors": errors}), 400

    # The model was trained on a pandas DataFrame, so build a one-row DataFrame
    # with the same feature names. This keeps the feature order explicit and
    # avoids scikit-learn's "missing feature names" warning in the logs.
    features_frame = pd.DataFrame(
        [dict(zip(FEATURE_NAMES, values))], columns=FEATURE_NAMES, dtype=float
    )
    prediction = float(MODEL.predict(features_frame)[0])
    prediction = round(max(0.0, min(100.0, prediction)), 1)

    return jsonify(
        {
            "prediction": prediction,
            "grade": grade_for(prediction),
            "band": band_for(prediction),
            "model": METRICS.get("model_name", "Random Forest Regressor"),
            "inputs": dict(zip(FEATURE_NAMES, values)),
        }
    )


@app.get("/api/model-info")
def model_info():
    return jsonify(
        {
            "model": METRICS.get("model_name", "Random Forest Regressor"),
            "target": METRICS.get("target", "final_score"),
            "features": FEATURES,
            "test_metrics": METRICS.get("random_forest_test_metrics", {}),
            "linear_baseline_test_metrics": METRICS.get(
                "linear_baseline_test_metrics", {}
            ),
            "dataset": METRICS.get("dataset", {}),
        }
    )


@app.get("/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "model_loaded": True,
            "model": METRICS.get("model_name", "Random Forest Regressor"),
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
