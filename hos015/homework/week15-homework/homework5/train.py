from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split


def train_model():
    # Synthetic demonstration data generated for this educational assignment.
    rng = np.random.default_rng(42)
    sample_count = 800

    study_hours = rng.uniform(0, 10, sample_count)
    attendance = rng.uniform(50, 100, sample_count)
    previous_score = rng.uniform(0, 100, sample_count)
    noise = rng.normal(0, 5, sample_count)

    final_score = np.clip(
        5 + 4.2 * study_hours + 0.22 * attendance
        + 0.35 * previous_score + noise,
        0, 100
    )

    X = np.column_stack((study_hours, attendance, previous_score))
    y = final_score

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=120,
        max_depth=10,
        random_state=42
    )
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    print(f"Mean Absolute Error: {mean_absolute_error(y_test, predictions):.2f}")
    print(f"R2 Score: {r2_score(y_test, predictions):.3f}")

    model_path = Path(__file__).resolve().parent / "model.pkl"
    joblib.dump(model, model_path)
    print(f"Trained model saved to: {model_path}")


if __name__ == "__main__":
    train_model()
