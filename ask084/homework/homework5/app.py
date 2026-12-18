from flask import Flask, request, render_template_string
import pickle
import numpy as np

app = Flask(__name__)

with open('model.pkl', 'rb') as f:
    model = pickle.load(f)

HTML = """
<!DOCTYPE html>
<html>
<head><title>Student Performance Prediction</title></head>
<body style="font-family: Arial; margin: 40px;">
    <h1>Student Performance Prediction</h1>
    <form method="POST">
        Hours Studied: <input type="number" step="0.1" name="hours" required><br><br>
        Attendance (%): <input type="number" step="0.1" name="attendance" required><br><br>
        <button type="submit">Predict Score</button>
    </form>
    {% if prediction %}
        <h2>Predicted Score: {{ prediction }}</h2>
    {% endif %}
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    prediction = None
    if request.method == 'POST':
        hours = float(request.form['hours'])
        attendance = float(request.form['attendance'])
        features = np.array([[hours, attendance]])
        result = model.predict(features)[0]
        prediction = round(float(result), 2)
    return render_template_string(HTML, prediction=prediction)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
