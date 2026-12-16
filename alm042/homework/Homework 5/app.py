"""Flask web application for Student Performance Prediction."""

from __future__ import annotations

import json
import math
from pathlib import Path

import joblib
import numpy as np
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "student_performance_model.pkl"
METRICS_PATH = BASE_DIR / "model" / "metrics.json"

FIELDS = [
    {
        "name": "study_hours_per_week",
        "label": "Study hours per week",
        "min": 0,
        "max": 20,
        "step": 0.5,
        "unit": "hours / week",
        "hint": "0 – 20 hours per week",
    },
    {
        "name": "attendance_percent",
        "label": "Attendance",
        "min": 0,
        "max": 100,
        "step": 1,
        "unit": "%",
        "hint": "0 – 100 %",
    },
    {
        "name": "previous_score",
        "label": "Previous score",
        "min": 0,
        "max": 100,
        "step": 1,
        "unit": "%",
        "hint": "0 – 100 %",
    },
    {
        "name": "assignments_completed",
        "label": "Assignments completed",
        "min": 0,
        "max": 10,
        "step": 1,
        "unit": "/ 10",
        "hint": "0 – 10 assignments",
    },
    {
        "name": "sleep_hours_per_night",
        "label": "Sleep hours per night",
        "min": 0,
        "max": 12,
        "step": 0.5,
        "unit": "hours / night",
        "hint": "0 – 12 hours per night",
    },
]

FEATURES = [field["name"] for field in FIELDS]

DEFAULT_INPUTS = {
    "study_hours_per_week": 10,
    "attendance_percent": 80,
    "previous_score": 70,
    "assignments_completed": 6,
    "sleep_hours_per_night": 7,
}

BANDS = [
    (85, "Excellent", "excellent"),
    (70, "Good", "good"),
    (50, "Average", "average"),
    (0, "Needs improvement", "needs-improvement"),
]

app = Flask(__name__)

model = joblib.load(MODEL_PATH)
metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))

if metrics.get("features") != FEATURES:
    raise RuntimeError("The model feature order does not match the web form.")


def performance_band(score: float) -> tuple[str, str]:
    for threshold, label, key in BANDS:
        if score >= threshold:
            return label, key
    return BANDS[-1][1], BANDS[-1][2]


def parse_input(payload: dict) -> tuple[list[float] | None, dict[str, float], list[str]]:
    """Validate incoming values and return feature values, clean inputs and errors."""
    values: list[float] = []
    clean: dict[str, float] = {}
    errors: list[str] = []

    for field in FIELDS:
        name = field["name"]
        raw = payload.get(name)

        if raw is None or str(raw).strip() == "":
            errors.append(f"{field['label']} is required.")
            continue

        try:
            value = float(raw)
        except (TypeError, ValueError):
            errors.append(f"{field['label']} must be a number.")
            continue

        if not math.isfinite(value):
            errors.append(f"{field['label']} must be a finite number.")
            continue

        if value < field["min"] or value > field["max"]:
            errors.append(
                f"{field['label']} must be between {field['min']} and {field['max']}."
            )
            continue

        values.append(value)
        clean[name] = value

    if errors:
        return None, clean, errors

    return values, clean, []


@app.get("/")
def index():
    return render_template(
        "index.html",
        fields=FIELDS,
        inputs=DEFAULT_INPUTS,
        result=None,
        errors=[],
        metrics=metrics,
    )


@app.post("/predict")
def predict():
    payload = request.form.to_dict()
    inputs = {**DEFAULT_INPUTS, **payload}
    values, clean, errors = parse_input(payload)

    if errors or values is None:
        return (
            render_template(
                "index.html",
                fields=FIELDS,
                inputs=inputs,
                result=None,
                errors=errors,
                metrics=metrics,
            ),
            400,
        )

    score = float(np.clip(model.predict(np.array([values], dtype=float))[0], 0, 100))
    score = round(score, 1)
    band_label, band_key = performance_band(score)

    result = {
        "score": score,
        "band_label": band_label,
        "band_key": band_key,
        "inputs": clean,
    }

    return render_template(
        "index.html",
        fields=FIELDS,
        inputs=inputs,
        result=result,
        errors=[],
        metrics=metrics,
    )


@app.post("/api/predict")
def api_predict():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        payload = request.form.to_dict()

    values, clean, errors = parse_input(payload)

    if errors or values is None:
        return jsonify({"ok": False, "errors": errors}), 400

    score = float(np.clip(model.predict(np.array([values], dtype=float))[0], 0, 100))
    score = round(score, 1)
    band_label, band_key = performance_band(score)

    return jsonify(
        {
            "ok": True,
            "prediction": score,
            "band": band_label,
            "band_key": band_key,
            "model": metrics["model"],
            "inputs": clean,
        }
    )


@app.get("/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "model": metrics["model"],
            "features": FEATURES,
            "r2": metrics["r2"],
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
