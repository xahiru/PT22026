"""Train a Student Performance Prediction model on a synthetic dataset."""
import joblib
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(42)
n = 1000
hours = rng.uniform(0, 10, n)         # study hours per day
attendance = rng.uniform(40, 100, n)  # percent
previous = rng.uniform(30, 100, n)    # previous exam score
sleep = rng.uniform(4, 10, n)         # hours per night

score = 3 * hours + 0.25 * attendance + 0.4 * previous + 1.0 * sleep - 5 + rng.normal(0, 4, n)
score = np.clip(score, 0, 100)

X = np.column_stack([hours, attendance, previous, sleep])
X_train, X_test, y_train, y_test = train_test_split(X, score, test_size=0.2, random_state=42)

model = LinearRegression().fit(X_train, y_train)
pred = model.predict(X_test)
print(f"MAE={mean_absolute_error(y_test, pred):.2f}  R2={r2_score(y_test, pred):.3f}")
joblib.dump(model, "model.joblib")
