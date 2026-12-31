"""Student Performance Prediction: web page and REST API."""
import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
model = joblib.load("model.joblib")

# Allowed range for each input: (label, lowest, highest)
INPUTS = {
    "study_hours": ("Study hours per week", 0, 40),
    "attendance": ("Attendance (%)", 40, 100),
    "previous_score": ("Previous score (0-100)", 30, 100),
    "sleep_hours": ("Sleep hours per night", 4, 10),
}


@app.get("/")
def home():
    return render_template("index.html", inputs=INPUTS)


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send the values as JSON."), 400

    values = {}
    for name, (label, low, high) in INPUTS.items():
        try:
            values[name] = float(data[name])
        except (KeyError, TypeError, ValueError):
            return jsonify(error=f"{label} must be a number."), 400
        if not low <= values[name] <= high:
            return jsonify(error=f"{label} must be between {low} and {high}."), 400

    score = float(model.predict(pd.DataFrame([values]))[0])
    score = round(min(max(score, 0), 100), 1)
    app.logger.warning("Prediction: %s -> %s", values, score)
    return jsonify(predicted_score=score, result="Pass" if score >= 60 else "At risk")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
