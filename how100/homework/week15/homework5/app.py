import joblib

from pathlib import Path
from flask import Flask, render_template, request


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "spam_classifier.joblib"

app = Flask(__name__)


# ==========================================
# LOAD TRAINED MODEL
# ==========================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Trained model not found: {MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)


# ==========================================
# EMAIL PREDICTION
# ==========================================

def predict_email(subject, message):

    email_text = f"{subject.strip()} {message.strip()}"

    prediction = model.predict([email_text])[0]

    probabilities = model.predict_proba([email_text])[0]

    confidence = max(probabilities) * 100

    if prediction == "spam":

        result = {
            "label": "SPAM EMAIL DETECTED",
            "status": "spam",
            "confidence": round(confidence, 2),
            "description": "This email may be suspicious."
        }

    else:

        result = {
            "label": "NOT SPAM (HAM)",
            "status": "ham",
            "confidence": round(confidence, 2),
            "description": "This email is classified as normal."
        }

    return result


# ==========================================
# HOME ROUTE
# ==========================================

@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    error = None

    subject = ""
    message = ""

    if request.method == "POST":

        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not subject and not message:

            error = "Please enter an email subject or message."

        else:

            try:
                result = predict_email(subject, message)

            except Exception:
                error = "Prediction failed. Please try again."

    return render_template(
        "index.html",
        result=result,
        error=error,
        subject=subject,
        message=message
    )


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )