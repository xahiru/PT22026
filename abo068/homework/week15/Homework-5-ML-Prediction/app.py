"""Flask web interface and REST API for the Student Performance Predictor."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "student_performance_model.joblib"
METRICS_PATH = BASE_DIR / "model" / "metrics.json"

ARTIFACT = joblib.load(MODEL_PATH)
MODEL = ARTIFACT["model"]
FEATURES = ARTIFACT["features"]

if METRICS_PATH.exists():
    METRICS = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
else:
    METRICS = {
        "model_type": "RandomForestRegressor",
        "features": FEATURES,
        "feature_labels": {},
        "feature_limits": {},
        "feature_importance": {},
        "test_metrics": {"r2": 0, "mae": 0, "rmse": 0},
        "dataset": {},
    }

FEATURE_LIMITS = METRICS["feature_limits"]

FIELD_CONFIG = [
    {
        "key": "study_hours_per_week",
        "label": "Study hours per week",
        "unit": "hrs",
        "default": 15,
        "hint": "Focused study time outside scheduled classes.",
    },
    {
        "key": "attendance_percent",
        "label": "Attendance rate",
        "unit": "%",
        "default": 85,
        "hint": "Share of classes and labs attended.",
    },
    {
        "key": "previous_exam_score",
        "label": "Previous exam score",
        "unit": "/100",
        "default": 72,
        "hint": "Most recent comparable assessment.",
    },
    {
        "key": "sleep_hours_per_night",
        "label": "Sleep per night",
        "unit": "hrs",
        "default": 7,
        "hint": "Average nightly sleep during the term.",
    },
]

app = Flask(__name__)
app.json.sort_keys = False


def score_band(score: float) -> dict[str, str]:
    """Turn a numeric prediction into a friendly band."""
    if score >= 85:
        return {
            "key": "excellent",
            "label": "Excellent",
            "message": "A very strong result is likely. Keep the current routine consistent.",
        }
    if score >= 70:
        return {
            "key": "on-track",
            "label": "On track",
            "message": "The current habits point to a solid result. Small, steady gains can push it higher.",
        }
    if score >= 60:
        return {
            "key": "needs-attention",
            "label": "Needs attention",
            "message": "The estimate suggests a few habits are working against the result. Consider a focused plan.",
        }
    return {
        "key": "at-risk",
        "label": "At risk",
        "message": "The estimate is below the target range. Extra support and a study routine are recommended.",
    }


def validate_input(payload: dict) -> tuple[dict[str, float], dict[str, str]]:
    values: dict[str, float] = {}
    errors: dict[str, str] = {}

    for feature in FEATURES:
        limits = FEATURE_LIMITS.get(feature, {})
        raw_value = payload.get(feature)

        if raw_value is None or str(raw_value).strip() == "":
            errors[feature] = "A value is required."
            continue

        if isinstance(raw_value, bool):
            errors[feature] = "Enter a number."
            continue

        try:
            value = float(raw_value)
        except (TypeError, ValueError):
            errors[feature] = "Enter a valid number."
            continue

        minimum = float(limits.get("min", 0))
        maximum = float(limits.get("max", 100))
        if not (minimum <= value <= maximum):
            errors[feature] = f"Enter a value between {minimum:g} and {maximum:g}."
            continue

        values[feature] = value

    return values, errors


@app.get("/")
def index():
    return render_template(
        "index.html",
        metrics=METRICS,
        features=FEATURES,
        feature_labels=METRICS.get("feature_labels", {}),
        feature_limits=FEATURE_LIMITS,
        fields=FIELD_CONFIG,
    )


@app.get("/api/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "model_loaded": True,
            "model_type": METRICS.get("model_type", "RandomForestRegressor"),
            "features": FEATURES,
        }
    )


@app.get("/api/model")
def model_info():
    return jsonify(
        {
            "model_type": METRICS.get("model_type"),
            "features": FEATURES,
            "feature_labels": METRICS.get("feature_labels", {}),
            "feature_limits": FEATURE_LIMITS,
            "test_metrics": METRICS.get("test_metrics", {}),
            "feature_importance": METRICS.get("feature_importance", {}),
            "dataset": METRICS.get("dataset", {}),
        }
    )


@app.post("/api/predict")
def predict():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return (
            jsonify(
                {
                    "error": "Request body must be a JSON object.",
                    "fields": {feature: "A value is required." for feature in FEATURES},
                }
            ),
            400,
        )

    values, errors = validate_input(payload)
    if errors:
        return jsonify({"error": "Please correct the highlighted fields.", "fields": errors}), 422

    input_vector = np.array([[values[feature] for feature in FEATURES]], dtype=float)
    raw_score = float(MODEL.predict(input_vector)[0])
    score = round(min(100.0, max(0.0, raw_score)), 1)
    band = score_band(score)

    return jsonify(
        {
            "predicted_score": score,
            "band": band,
            "inputs": values,
            "model": METRICS.get("model_type", "RandomForestRegressor"),
        }
    )


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "API endpoint not found."}), 404
    return render_template("index.html", metrics=METRICS, features=FEATURES,
                           feature_labels=METRICS.get("feature_labels", {}),
                           feature_limits=FEATURE_LIMITS, fields=FIELD_CONFIG), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
