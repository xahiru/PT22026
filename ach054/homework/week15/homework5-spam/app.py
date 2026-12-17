import joblib
from flask import Flask, render_template_string, request

app = Flask(__name__)
model = joblib.load("model.joblib")

PAGE = """
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Email Spam Classifier</title>
<h1>Email Spam Classifier</h1>
<form method="post">
  <label for="message">Type an email message</label><br>
  <textarea id="message" name="message" required>{{ message }}</textarea><br>
  <button>Predict</button>
</form>
{% if prediction %}
  <p>Prediction: <strong>{{ prediction }}</strong></p>
{% endif %}
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    message = request.form.get("message", "").strip()
    prediction = model.predict([message])[0] if message else ""
    return render_template_string(PAGE, message=message, prediction=prediction)