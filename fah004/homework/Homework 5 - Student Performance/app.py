
from flask import Flask, render_template_string, request
import joblib
import os

app = Flask(__name__)

model = joblib.load("student_model.pkl")

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Student Performance Prediction</title>
    <style>
        body {
            font-family: Arial;
            background: #f0f4f8;
            text-align: center;
            padding: 40px;
        }
        .container {
            background: white;
            padding: 30px;
            max-width: 450px;
            margin: auto;
            border-radius: 12px;
            box-shadow: 0 3px 12px #ccc;
        }
        input, button {
            width: 90%;
            padding: 12px;
            margin: 10px;
            box-sizing: border-box;
        }
        button {
            background: #2563eb;
            color: white;
            border: none;
            cursor: pointer;
        }
        h2 { color: #2563eb; }
        .result { color: green; font-size: 22px; }
    </style>
</head>
<body>
    <div class="container">
        <h2>Student Performance Prediction</h2>
        <form method="POST">
            <input type="number" name="hours"
                   placeholder="Study Hours (1-10)"
                   min="1" max="10" step="0.1" required>

            <input type="number" name="attendance"
                   placeholder="Attendance (50-100)"
                   min="50" max="100" required>

            <input type="number" name="previous"
                   placeholder="Previous Score (0-100)"
                   min="0" max="100" required>

            <button type="submit">Predict Score</button>
        </form>

        {% if prediction is not none %}
            <p class="result">
                Predicted Exam Score: {{ prediction }} / 100
            </p>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None

    if request.method == "POST":
        hours = float(request.form["hours"])
        attendance = float(request.form["attendance"])
        previous = float(request.form["previous"])

        result = model.predict([[hours, attendance, previous]])
        prediction = round(max(0, min(100, result[0])), 2)

    return render_template_string(HTML, prediction=prediction)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
