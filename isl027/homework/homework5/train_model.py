from pathlib import Path
import json
import joblib
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

FEATURES = [
    "study_hours",
    "attendance",
    "previous_score",
    "assignment_score"
]

rng = np.random.default_rng(42)
n_samples = 3000

study_hours = rng.uniform(0, 10, n_samples)
attendance = rng.uniform(0, 100, n_samples)
previous_score = rng.uniform(0, 100, n_samples)
assignment_score = rng.uniform(0, 100, n_samples)

noise = rng.normal(0, 6, n_samples)

final_score = np.clip(
    0.30 * previous_score
    + 2.5 * study_hours
    + 0.12 * attendance
    + 0.20 * assignment_score
    + noise,
    0,
    100
)

X = np.column_stack([
    study_hours,
    attendance,
    previous_score,
    assignment_score
])

X_train, X_test, y_train, y_test = train_test_split(
    X,
    final_score,
    test_size=0.20,
    random_state=42
)

model = RandomForestRegressor(
    n_estimators=160,
    max_depth=12,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

metrics = {
    "dataset_type": "synthetic_demo",
    "training_samples": int(len(y_train)),
    "test_samples": int(len(y_test)),
    "mae": round(float(mean_absolute_error(y_test, predictions)), 3),
    "rmse": round(float(np.sqrt(mean_squared_error(y_test, predictions))), 3),
    "r2": round(float(r2_score(y_test, predictions)), 3),
    "note": "Synthetic demonstration data, not real student records."
}

joblib.dump(
    {"model": model, "feature_names": FEATURES},
    BASE_DIR / "model.joblib"
)

np.savetxt(
    DATA_DIR / "student_performance_synthetic.csv",
    np.column_stack([X, final_score]),
    delimiter=",",
    header="study_hours,attendance,previous_score,assignment_score,final_score",
    comments="",
    fmt="%.3f"
)

with open(BASE_DIR / "metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)

print("MODEL TRAINING SUCCESSFUL")
print("Model: Random Forest Regressor")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))
print("Metrics:", metrics)
print("Model saved:", BASE_DIR / "model.joblib")
