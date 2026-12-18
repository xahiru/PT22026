"""
Homework 5 - Student Performance Prediction (Flask web app + REST API)
Student: NEHAL_20243120040

GET  /              -> web form
POST /              -> prediction shown on the page
POST /api/predict   -> JSON prediction
GET  /health        -> health check
"""
import logging
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("student-predictor")

bundle = joblib.load(Path(__file__).parent / "model" / "student_model.joblib")
MODEL, FEATURES = bundle["model"], bundle["features"]

LIMITS = {
    "study_hours": (0, 40),
    "attendance": (0, 100),
    "previous_score": (0, 100),
    "sleep_hours": (0, 14),
    "assignments_done": (0, 10),
}

app = Flask(__name__)


def predict(values: dict) -> dict:
    row = {}
    for f in FEATURES:
        if f not in values or str(values[f]).strip() == "":
            raise ValueError(f"Missing value for '{f}'")
        v = float(values[f])
        lo, hi = LIMITS[f]
        if not lo <= v <= hi:
            raise ValueError(f"'{f}' must be between {lo} and {hi}")
        row[f] = v
    score = float(MODEL.predict(pd.DataFrame([row], columns=FEATURES))[0])
    score = max(0.0, min(100.0, score))
    grade = "A" if score >= 85 else "B" if score >= 75 else "C" if score >= 65 else "D" if score >= 60 else "F"
    result = {"predicted_score": round(score, 1), "grade": grade, "pass": score >= 60, "input": row}
    log.info("Prediction: %s -> %.1f (%s)", row, score, grade)
    return result


@app.route("/", methods=["GET", "POST"])
def index():
    result, error, values = None, None, {}
    if request.method == "POST":
        values = request.form.to_dict()
        try:
            result = predict(values)
        except ValueError as e:
            error = str(e)
    return render_template("index.html", result=result, error=error, values=values,
                           mae=bundle["mae"], r2=bundle["r2"])


@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json(silent=True) or {}
    try:
        return jsonify(predict(data))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route("/health")
def health():
    return jsonify({"status": "ok", "model": type(MODEL).__name__})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
