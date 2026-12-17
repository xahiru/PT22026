"""Flask web app and REST API for the Student Performance Prediction model."""
import json
import os

import joblib
import numpy as np
from flask import Flask, jsonify, render_template, request

HERE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
model = joblib.load(os.path.join(HERE, "model.pkl"))

with open(os.path.join(HERE, "metrics.json")) as f:
    METRICS = json.load(f)

# name, label, minimum, maximum
FIELDS = [
    ("study_hours", "Study hours per week", 0, 60),
    ("attendance", "Attendance (%)", 0, 100),
    ("previous_score", "Previous exam score", 0, 100),
]


def parse(values):
    """Convert the incoming values to floats and validate their ranges."""
    parsed, errors = {}, []
    for name, label, low, high in FIELDS:
        try:
            number = float(values.get(name))
        except (TypeError, ValueError):
            errors.append(f"{label} must be a number.")
            continue
        if not low <= number <= high:
            errors.append(f"{label} must be between {low} and {high}.")
            continue
        parsed[name] = number
    return parsed, errors


def predict(parsed):
    row = np.array([[parsed[name] for name, *_ in FIELDS]])
    probability = float(model.predict_proba(row)[0][1])
    label = "Likely to pass" if probability >= 0.5 else "At risk of failing"
    return {"prediction": label, "pass_probability": round(probability, 3)}


@app.route("/", methods=["GET", "POST"])
def index():
    result, errors = None, []
    form = {name: "" for name, *_ in FIELDS}
    if request.method == "POST":
        form = {name: request.form.get(name, "") for name, *_ in FIELDS}
        parsed, errors = parse(request.form)
        if not errors:
            result = predict(parsed)
    return render_template("index.html", fields=FIELDS, form=form,
                           result=result, errors=errors, metrics=METRICS)


@app.route("/api/predict", methods=["POST"])
def api_predict():
    parsed, errors = parse(request.get_json(silent=True) or {})
    if errors:
        return jsonify({"errors": errors}), 400
    return jsonify(predict(parsed))


@app.route("/health")
def health():
    return jsonify({"status": "ok", "model": METRICS["model"]})
