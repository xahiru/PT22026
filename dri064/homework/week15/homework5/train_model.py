"""Train the student performance model and save it to model.joblib.

The data is SYNTHETIC: it is generated below with a fixed random seed, so the
results can be repeated. It shows how the app works. It does not describe real
students.
"""
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["study_hours", "attendance", "previous_score", "sleep_hours"]


def make_data(n=1000):
    rng = np.random.default_rng(42)
    data = pd.DataFrame({
        "study_hours": rng.uniform(0, 40, n).round(1),       # per week
        "attendance": rng.uniform(40, 100, n).round(0),      # percent
        "previous_score": rng.uniform(30, 100, n).round(0),  # out of 100
        "sleep_hours": rng.uniform(4, 10, n).round(1),       # per night
    })
    score = (
        0.7 * data["study_hours"]
        + 0.25 * data["attendance"]
        + 0.4 * data["previous_score"]
        + 1.0 * data["sleep_hours"]
        - 8
        + rng.normal(0, 5, n)                                # random noise
    )
    data["final_score"] = score.clip(0, 100).round(1)
    return data


if __name__ == "__main__":
    data = make_data()
    data.to_csv("student_data.csv", index=False)

    # Keep 20% of the rows to test the model on data it has not seen
    x_train, x_test, y_train, y_test = train_test_split(
        data[FEATURES], data["final_score"], test_size=0.2, random_state=42
    )
    model = make_pipeline(StandardScaler(), LinearRegression())
    model.fit(x_train, y_train)

    predicted = model.predict(x_test)
    print(f"Test rows: {len(x_test)}")
    print(f"Mean absolute error: {mean_absolute_error(y_test, predicted):.2f} points")
    print(f"R2 score: {r2_score(y_test, predicted):.3f}")

    joblib.dump(model, "model.joblib")
    print("Saved model.joblib")
