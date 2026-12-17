"""Train the Student Performance model and save it to model/.

The dataset is generated here with a fixed random seed, so no download is needed
and every run gives the same data. The final score depends on study hours,
attendance, previous score and sleep, plus some random noise.
"""
import json
import os

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

FEATURES = ["study_hours", "attendance", "previous_score", "sleep_hours"]
MODEL_DIR = "model"


def make_dataset(n=1500, seed=42):
    rng = np.random.default_rng(seed)
    study_hours = rng.uniform(0, 40, n)        # hours studied per week
    attendance = rng.uniform(50, 100, n)       # attendance in percent
    previous_score = rng.uniform(30, 100, n)   # score in the previous exam
    sleep_hours = rng.uniform(4, 10, n)        # average sleep per night

    final_score = (
        8
        + 0.45 * previous_score
        + 0.80 * study_hours
        + 0.25 * attendance
        + 1.2 * np.minimum(sleep_hours, 8)     # more sleep helps up to about 8 hours
        + rng.normal(0, 4, n)
    )
    final_score = np.clip(final_score, 0, 100)
    X = np.column_stack([study_hours, attendance, previous_score, sleep_hours])
    return X, final_score


def main():
    X, y = make_dataset()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    metrics = {
        "r2": round(float(r2_score(y_test, predictions)), 3),
        "mae": round(float(mean_absolute_error(y_test, predictions)), 2),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
    }

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODEL_DIR, "student_model.joblib"))
    with open(os.path.join(MODEL_DIR, "metrics.json"), "w") as f:
        json.dump(metrics, f)

    print("Model trained and saved to", MODEL_DIR)
    print("Metrics:", metrics)


if __name__ == "__main__":
    main()
