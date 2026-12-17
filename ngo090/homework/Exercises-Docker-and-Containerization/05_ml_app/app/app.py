from pathlib import Path

import joblib
from flask import Flask, render_template, request


app = Flask(__name__)

model_path = Path(__file__).parent / "model.joblib"
model = joblib.load(model_path)


@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None
    text = ""

    if request.method == "POST":
        text = request.form.get("text", "").strip()

        if text:
            prediction = model.predict([text])[0]

    return render_template(
        "index.html",
        prediction=prediction,
        text=text,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)