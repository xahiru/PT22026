
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib

# Generate sample student performance data
np.random.seed(42)

study_hours = np.random.uniform(1, 10, 200)
attendance = np.random.uniform(50, 100, 200)
previous_score = np.random.uniform(30, 100, 200)

X = np.column_stack((study_hours, attendance, previous_score))

# Generate exam scores
y = (
    study_hours * 3
    + attendance * 0.25
    + previous_score * 0.35
    + np.random.normal(0, 5, 200)
)

y = np.clip(y, 0, 100)

# Train the model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

# Save trained model
joblib.dump(model, "student_model.pkl")

print("Model trained and saved successfully!")
