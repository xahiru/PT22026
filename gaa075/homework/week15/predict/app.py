import json
from flask import Flask, render_template, request, send_file

app = Flask(__name__)
with open("model.json") as source:
    model = json.load(source)


@app.get("/style.css")
def style():
    return send_file("style.css")


@app.route("/", methods=["GET", "POST"])
def forecast():
    result = None
    hours, attendance = 4, 85
    if request.method == "POST":
        hours = request.form.get("hours", type=float)
        attendance = request.form.get("attendance", type=float)
        if hours is None or attendance is None or not (0 <= hours <= 12 and 0 <= attendance <= 100):
            return "Invalid hours or attendance", 400
        a, b = model["weights"]
        score = model["bias"] + hours * a + attendance * b
        result = round(max(0, min(100, score)), 1)
    return render_template("index.html", hours=hours, attendance=attendance, result=result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
