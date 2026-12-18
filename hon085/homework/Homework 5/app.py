"""HTTP interface to the saved scikit-learn regression parameters."""

import json
import math
from pathlib import Path

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8192
MODEL = json.loads(Path(__file__).with_name("model.json").read_text(encoding="utf-8"))
FIELDS = {
    "hours": ("Study hours per week", 30, "h"),
    "attendance": ("Class attendance", 100, "%"),
    "coursework": ("Coursework average", 100, "%"),
    "previous": ("Previous exam score", 100, "%"),
}
DEFAULTS = {"hours": 12, "attendance": 90, "coursework": 84, "previous": 72}


def parse_inputs(payload):
    if not isinstance(payload, dict) or set(payload) != set(FIELDS):
        raise ValueError("Supply all four fields: " + ", ".join(FIELDS) + ".")
    values = {}
    for key, (name, limit, _) in FIELDS.items():
        value = payload[key]
        if type(value) in (float, int, str):
            try:
                number = float(value)
                if math.isfinite(number) and 0 <= number <= limit:
                    values[key] = number
                    continue
            except (OverflowError, ValueError):
                pass
        raise ValueError(f"{name} must be a number between 0 and {limit}.")
    return values


def predict(values):
    # A fitted LinearRegression predicts the intercept plus a weighted sum.
    score = MODEL["intercept"] + sum(
        weight * values[key] for key, weight in MODEL["coefficients"].items()
    )
    return round(max(0.0, min(100.0, score)), 1)


def scenario(values):
    return {
        "prediction": predict(values),
        "curve": [
            {"hours": h, "score": predict({**values, "hours": h})}
            for h in range(0, 31, 5)
        ],
    }


@app.get("/")
def home():
    return render_template(
        "index.html", fields=FIELDS, inputs=DEFAULTS,
        model=MODEL, initial=scenario(DEFAULTS)
    )


@app.get("/health")
def health():
    return jsonify(status="ok", model=MODEL["algorithm"])


@app.post("/api/predict")
def api_predict():
    try:
        values = parse_inputs(request.get_json(silent=True))
    except ValueError as error:
        return jsonify(error=str(error)), 400
    result = scenario(values)
    app.logger.info("Generated a score estimate")
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
