"""Train a Student Performance Prediction model with scikit-learn.

Creates a synthetic dataset of 1000 students, trains a Random Forest to predict
pass/fail, and saves the trained model (model.pkl) and its metrics (metrics.json).
"""
import json
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

HERE = os.path.dirname(os.path.abspath(__file__))
FEATURES = ["study_hours", "attendance", "previous_score"]


def make_dataset(n=1000, seed=42):
    rng = np.random.default_rng(seed)
    study_hours = rng.uniform(0, 40, n)       # study hours per week
    attendance = rng.uniform(40, 100, n)      # attendance percentage
    previous_score = rng.uniform(30, 100, n)  # previous exam score
    final = (0.45 * previous_score + 0.25 * attendance
             + 0.9 * study_hours + rng.normal(0, 5, n))
    passed = (final >= 62).astype(int)
    return pd.DataFrame({
        "study_hours": study_hours.round(1),
        "attendance": attendance.round(1),
        "previous_score": previous_score.round(1),
        "passed": passed,
    })


def main():
    df = make_dataset()
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    df.to_csv(os.path.join(HERE, "data", "students.csv"), index=False)

    X_train, X_test, y_train, y_test = train_test_split(
        df[FEATURES], df["passed"], test_size=0.2, random_state=42, stratify=df["passed"]
    )
    model = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42)
    model.fit(X_train.values, y_train.values)

    accuracy = accuracy_score(y_test, model.predict(X_test.values))
    joblib.dump(model, os.path.join(HERE, "model.pkl"))
    metrics = {
        "model": "RandomForestClassifier",
        "features": FEATURES,
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "test_accuracy": round(float(accuracy), 3),
    }
    with open(os.path.join(HERE, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"Model trained. Test accuracy: {accuracy:.3f}")


if __name__ == "__main__":
    main()
