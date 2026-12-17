import csv
import json
from sklearn.linear_model import LinearRegression

with open("samples.csv") as source:
    rows = list(csv.DictReader(source))
features = [[float(r["hours"]), float(r["attendance"])] for r in rows]
scores = [float(r["score"]) for r in rows]
model = LinearRegression().fit(features, scores)
with open("model.json", "w") as target:
    json.dump({"weights": model.coef_.tolist(), "bias": model.intercept_}, target, indent=2)
