import joblib
from flask import Flask, request, render_template, jsonify

app = Flask(__name__)
model = joblib.load("model.pkl")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    hours = float(request.form["study_hours"])
    attendance = float(request.form["attendance"])
    previous = float(request.form["previous_score"])

    score = model.predict([[hours, attendance, previous]])[0]
    score = max(0, min(100, float(score)))

    return render_template(
        "index.html",
        prediction=round(score, 2),
        study_hours=hours,
        attendance=attendance,
        previous_score=previous,
    )


@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json()
    score = model.predict([[
        data["study_hours"],
        data["attendance"],
        data["previous_score"],
    ]])[0]
    return jsonify({"predicted_score": round(max(0, min(100, float(score))), 2)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)