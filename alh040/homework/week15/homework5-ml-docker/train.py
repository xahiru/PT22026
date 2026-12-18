"""
Homework 5 - Student Performance Prediction (training script)
Student: NEHAL_20243120040

Creates a reproducible synthetic dataset of students, trains a scikit-learn
model that predicts the final exam score (0-100), evaluates it and saves it to
model/student_model.joblib.
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

FEATURES = ["study_hours", "attendance", "previous_score", "sleep_hours", "assignments_done"]
OUT_DIR = Path(__file__).parent / "model"


def make_dataset(n: int = 1000, seed: int = 42) -> pd.DataFrame:
    """Synthetic but realistic data: more study, attendance and assignments -> higher score."""
    rng = np.random.default_rng(seed)
    study = rng.uniform(0, 20, n)              # hours per week
    attendance = rng.uniform(40, 100, n)       # percent
    previous = rng.uniform(30, 100, n)         # previous exam score
    sleep = rng.uniform(4, 10, n)              # hours per night
    assignments = rng.integers(0, 11, n)       # out of 10
    score = (
        10
        + 1.4 * study
        + 0.25 * attendance
        + 0.35 * previous
        - 1.2 * np.abs(sleep - 7.5)            # too little or too much sleep hurts
        + 1.5 * assignments
        + rng.normal(0, 4, n)
    )
    score = np.clip(score, 0, 100)
    return pd.DataFrame({
        "study_hours": study.round(1),
        "attendance": attendance.round(1),
        "previous_score": previous.round(1),
        "sleep_hours": sleep.round(1),
        "assignments_done": assignments,
        "final_score": score.round(1),
    })


def main():
    df = make_dataset()
    OUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUT_DIR / "student_data.csv", index=False)

    X, y = df[FEATURES], df["final_score"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
    model.fit(X_train, y_train)

    pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, pred)
    r2 = r2_score(y_test, pred)
    print(f"Test MAE: {mae:.2f} points | Test R^2: {r2:.3f}")

    joblib.dump({"model": model, "features": FEATURES, "mae": round(mae, 2), "r2": round(r2, 3)},
                OUT_DIR / "student_model.joblib", compress=3)
    print(f"Saved model to {OUT_DIR / 'student_model.joblib'}")


if __name__ == "__main__":
    main()
