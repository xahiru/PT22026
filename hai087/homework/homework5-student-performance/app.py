"""Flask app that predicts whether a student will pass."""
import joblib
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
app.logger.setLevel("INFO")
model = joblib.load("model.pkl")

FIELDS = ("hours", "attendance", "previous")

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Student Performance Prediction</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f2f4f8; margin: 0; padding: 20px; color: #222; }
    .box { max-width: 520px; margin: auto; background: #fff; padding: 24px 32px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
    h1 { color: #1f4e79; margin-top: 0; }
    label { display: block; margin-top: 14px; font-weight: bold; }
    input { width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; }
    button { margin-top: 18px; background: #1f4e79; color: #fff; border: none; padding: 10px 18px; border-radius: 4px; cursor: pointer; font-size: 15px; }
    .result { margin-top: 20px; padding: 14px; border-radius: 6px; font-size: 18px; }
    .pass { background: #d9f2e0; }
    .fail { background: #f8d7da; }
    .error { background: #fff3cd; }
  </style>
</head>
<body>
<div class="box">
  <h1>Student Performance Prediction</h1>
  <form method="post" action="/predict">
    <label>Study hours per day (0 - 10)</label>
    <input type="number" step="0.1" min="0" max="10" name="hours" value="{{ values.hours }}" required>
    <label>Attendance % (0 - 100)</label>
    <input type="number" step="0.1" min="0" max="100" name="attendance" value="{{ values.attendance }}" required>
    <label>Previous exam score (0 - 100)</label>
    <input type="number" step="0.1" min="0" max="100" name="previous" value="{{ values.previous }}" required>
    <button type="submit">Predict</button>
  </form>
  {% if error %}
    <div class="result error">{{ error }}</div>
  {% elif result %}
    <div class="result {{ 'pass' if result.prediction == 'Pass' else 'fail' }}">
      Prediction: <strong>{{ result.prediction }}</strong><br>
      Probability of passing: {{ result.pass_probability }}
    </div>
  {% endif %}
</div>
</body>
</html>"""


def make_prediction(hours, attendance, previous):
    probability = float(model.predict_proba([[hours, attendance, previous]])[0][1])
    result = {
        "prediction": "Pass" if probability >= 0.5 else "Fail",
        "pass_probability": round(probability, 3),
    }
    app.logger.info(
        "Prediction: hours=%s attendance=%s previous=%s -> %s (%s)",
        hours, attendance, previous, result["prediction"], result["pass_probability"],
    )
    return result


@app.route("/")
def index():
    return render_template_string(
        PAGE, result=None, error=None, values={"hours": "", "attendance": "", "previous": ""}
    )


@app.route("/predict", methods=["POST"])
def predict_form():
    values = {k: request.form.get(k, "") for k in FIELDS}
    try:
        numbers = [float(values[k]) for k in FIELDS]
    except ValueError:
        return render_template_string(
            PAGE, result=None, error="Please enter valid numbers.", values=values
        ), 400
    return render_template_string(
        PAGE, result=make_prediction(*numbers), error=None, values=values
    )


@app.route("/api/predict", methods=["POST"])
def predict_api():
    data = request.get_json(silent=True) or {}
    try:
        numbers = [float(data[k]) for k in FIELDS]
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Send JSON with numeric hours, attendance and previous"), 400
    return jsonify(make_prediction(*numbers))


@app.route("/health")
def health():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
