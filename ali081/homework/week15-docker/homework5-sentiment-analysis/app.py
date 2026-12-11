from pathlib import Path
from time import perf_counter

import joblib
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

MODEL_PATH = (
    Path(__file__).resolve().parent
    / "models"
    / "model.joblib"
)

model = joblib.load(MODEL_PATH)


def analyze_sentiment(text):
    if not isinstance(text, str):
        raise ValueError("Input must be text.")

    text = text.strip()

    if not text:
        raise ValueError("Please enter a product review.")

    if len(text) > 2000:
        raise ValueError("Review must not exceed 2000 characters.")

    if not any(char.isalpha() for char in text):
        raise ValueError("Please enter a meaningful text review.")

    start = perf_counter()

    # Check whether the review contains known features
    vector = model.named_steps["tfidf"].transform([text])

    if vector.nnz == 0:
        raise ValueError(
            "The review contains no recognized training vocabulary."
        )

    probabilities = model.predict_proba([text])[0]
    classes = model.classes_

    scores = {
        str(label): round(float(probability) * 100, 2)
        for label, probability in zip(classes, probabilities)
    }

    prediction = max(scores, key=scores.get)
    confidence = scores[prediction]

    elapsed = (perf_counter() - start) * 1000

    return {
        "prediction": prediction,
        "confidence": confidence,
        "positive": scores["Positive"],
        "negative": scores["Negative"],
        "processing_time": round(elapsed, 2),
        "uncertain": confidence < 60
    }


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    review = ""

    if request.method == "POST":
        review = request.form.get("review", "")

        try:
            result = analyze_sentiment(review)
        except ValueError as exc:
            error = str(exc)

    return render_template(
        "index.html",
        review=review,
        result=result,
        error=error
    )


@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request."}), 400

    try:
        return jsonify(analyze_sentiment(data.get("text", "")))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "model": "Logistic Regression"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
