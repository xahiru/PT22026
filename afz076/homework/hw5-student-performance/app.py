"""Flask app: web form and JSON API for student performance prediction."""
import json
import logging
import os

import joblib
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

MODEL_PATH = os.path.join("model", "student_model.joblib")
METRICS_PATH = os.path.join("model", "metrics.json")
model = joblib.load(MODEL_PATH)
with open(METRICS_PATH) as f:
    metrics = json.load(f)

# name -> (label, minimum, maximum)
FIELDS = {
    "study_hours": ("Study hours per week", 0, 40),
    "attendance": ("Attendance (%)", 0, 100),
    "previous_score": ("Previous exam score", 0, 100),
    "sleep_hours": ("Sleep hours per night", 0, 12),
}


def parse_inputs(source):
    """Read and validate the four inputs. Returns (values, errors)."""
    values, errors = {}, []
    for name, (label, low, high) in FIELDS.items():
        raw = source.get(name)
        try:
            number = float(raw)
        except (TypeError, ValueError):
            errors.append(f"{label}: enter a number.")
            continue
        if not low <= number <= high:
            errors.append(f"{label}: must be between {low} and {high}.")
            continue
        values[name] = number
    return values, errors


def predict(values):
    row = [[values["study_hours"], values["attendance"], values["previous_score"], values["sleep_hours"]]]
    score = float(model.predict(row)[0])
    score = max(0.0, min(100.0, score))
    if score >= 85:
        category = "Excellent"
    elif score >= 70:
        category = "Good"
    elif score >= 60:
        category = "Pass"
    else:
        category = "At risk"
    app.logger.info("Prediction input=%s score=%.1f category=%s", values, score, category)
    return round(score, 1), category


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", fields=FIELDS, form={}, result=None, errors=[], metrics=metrics)


@app.route("/predict", methods=["POST"])
def predict_form():
    values, errors = parse_inputs(request.form)
    result = None
    if not errors:
        score, category = predict(values)
        result = {"score": score, "category": category}
    return render_template("index.html", fields=FIELDS, form=request.form, result=result, errors=errors, metrics=metrics)


@app.route("/api/predict", methods=["GET", "POST"])
def predict_api():
    source = request.get_json(silent=True) if request.method == "POST" else request.args
    values, errors = parse_inputs(source or {})
    if errors:
        return jsonify({"errors": errors}), 400
    score, category = predict(values)
    return jsonify({"input": values, "predicted_score": score, "category": category})


@app.route("/health")
def health():
    return jsonify({"status": "ok", "model_metrics": metrics})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
