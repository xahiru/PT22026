import joblib
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
model = joblib.load("model.joblib")

FIELDS = {  # name: (min, max)
    "study_hours": (0, 24),
    "attendance": (0, 100),
    "previous_score": (0, 100),
    "sleep_hours": (0, 24),
}


def predict(data):
    values = []
    for name, (low, high) in FIELDS.items():
        try:
            value = float(data[name])
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"'{name}' is required and must be a number")
        if not low <= value <= high:
            raise ValueError(f"'{name}' must be between {low} and {high}")
        values.append(value)
    score = round(float(min(100, max(0, model.predict([values])[0]))), 1)
    return {"predicted_score": score, "result": "Pass" if score >= 60 else "Fail"}


@app.route("/", methods=["GET", "POST"])
def index():
    output, error = None, None
    if request.method == "POST":
        try:
            output = predict(request.form)
        except ValueError as exc:
            error = str(exc)
    return render_template("index.html", output=output, error=error, form=request.form)


@app.post("/predict")
def api():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object"), 400
    try:
        return jsonify(predict(data))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
