from pathlib import Path

import joblib
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.pkl"

if not MODEL_PATH.exists():
    from train import train_model
    train_model()

model = joblib.load(MODEL_PATH)
app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        study_hours = float(request.form.get("study_hours", ""))
        attendance = float(request.form.get("attendance", ""))
        previous_score = float(request.form.get("previous_score", ""))

        if not 0 <= study_hours <= 10:
            raise ValueError("Study hours must be between 0 and 10.")
        if not 0 <= attendance <= 100:
            raise ValueError("Attendance must be between 0 and 100.")
        if not 0 <= previous_score <= 100:
            raise ValueError("Previous score must be between 0 and 100.")

        result = float(model.predict([[study_hours, attendance, previous_score]])[0])
        prediction = round(max(0, min(100, result)), 1)

        return render_template(
            "index.html",
            prediction=prediction,
            values=request.form
        )
    except (TypeError, ValueError):
        return render_template(
            "index.html",
            error="Please enter valid values within the given ranges.",
            values=request.form
        )


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
