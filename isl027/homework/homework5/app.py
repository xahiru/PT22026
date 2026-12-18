from pathlib import Path
import json
import math
import os
import threading
import time
import webbrowser
from urllib.error import URLError
from urllib.request import urlopen

import joblib
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent

artifact = joblib.load(BASE_DIR / "model.joblib")
MODEL = artifact["model"]

FEATURES = artifact["feature_names"]

with open(BASE_DIR / "metrics.json", encoding="utf-8") as file:
    METRICS = json.load(file)

LIMITS = {
    "study_hours": (0, 10),
    "attendance": (0, 100),
    "previous_score": (0, 100),
    "assignment_score": (0, 100),
}

DEFAULTS = {
    "study_hours": 5,
    "attendance": 85,
    "previous_score": 70,
    "assignment_score": 80,
}

LABELS = {
    "study_hours": "Study hours",
    "attendance": "Attendance",
    "previous_score": "Previous score",
    "assignment_score": "Assignment score",
}

app = Flask(__name__)


def make_prediction(payload):
    values = {}
    errors = {}

    for field, (minimum, maximum) in LIMITS.items():
        raw = payload.get(field, "")

        try:
            if isinstance(raw, bool):
                raise ValueError
            value = float(raw)

            if not math.isfinite(value):
                raise ValueError

            if not minimum <= value <= maximum:
                errors[field] = (
                    f"Enter a value between {minimum} and {maximum}."
                )
                continue

            values[field] = value

        except (TypeError, ValueError):
            errors[field] = "Enter a valid number."

    if errors:
        return None, errors

    features = [[values[name] for name in FEATURES]]

    score = float(MODEL.predict(features)[0])
    score = max(0.0, min(100.0, score))

    if score >= 85:
        category = "High range"
    elif score >= 70:
        category = "Upper-middle range"
    elif score >= 50:
        category = "Middle range"
    else:
        category = "Lower range"

    result = {
        "predicted_score": round(score, 2),
        "category": category,
        "inputs": values,
        "message": (
            "This is an educational estimate from a model "
            "trained on synthetic demonstration data."
        ),
    }

    return result, {}


@app.get("/")
def home():
    return render_template(
        "index.html",
        defaults=DEFAULTS,
        metrics=METRICS,
        result=None,
        errors={},
    )


@app.post("/predict")
def predict_form():
    result, errors = make_prediction(request.form)

    return render_template(
        "index.html",
        defaults=DEFAULTS,
        metrics=METRICS,
        result=result,
        errors=errors,
    ), 400 if errors else 200


@app.post("/api/predict")
def predict_api():
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "A JSON object is required."}), 400

    result, errors = make_prediction(payload)

    if errors:
        return jsonify({"errors": errors}), 400

    return jsonify(result), 200


@app.get("/health")
def health():
    return jsonify({
        "status": "healthy",
        "model": "Random Forest Regressor",
        "model_loaded": MODEL is not None,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    url = f"http://127.0.0.1:{port}"

    def open_browser_when_ready():
        deadline = time.monotonic() + 30

        while time.monotonic() < deadline:
            try:
                with urlopen(f"{url}/health", timeout=1) as response:
                    if response.status == 200:
                        webbrowser.open_new(url)
                        return
            except (URLError, TimeoutError, OSError):
                time.sleep(0.25)

    # Do not launch a browser inside Docker.
    if not Path("/.dockerenv").exists():
        threading.Thread(
            target=open_browser_when_ready,
            name="browser-launcher",
            daemon=True,
        ).start()

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False,
        use_reloader=False,
    )
