"""Train a simple linear regression model to predict a student's final score.

Input features:
  - study_hours    : hours studied per week
  - attendance     : attendance percentage
  - previous_score : score of the previous exam

The training data is generated with a fixed random seed so the result is reproducible.
"""
import numpy as np
import joblib
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

rng = np.random.default_rng(42)
n = 300

study_hours = rng.uniform(0, 10, n)
attendance = rng.uniform(40, 100, n)
previous_score = rng.uniform(30, 100, n)

# Final score = study effect + attendance effect + previous score effect + a little noise
final_score = 2.0 * study_hours + 0.35 * attendance + 0.40 * previous_score + rng.normal(0, 3, n)
final_score = np.clip(final_score, 0, 100)

X = np.column_stack([study_hours, attendance, previous_score])
y = final_score

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = LinearRegression()
model.fit(X_train, y_train)

predictions = model.predict(X_test)
print("Training samples:", len(X_train))
print("Testing samples :", len(X_test))
print("Mean Absolute Error: %.2f" % mean_absolute_error(y_test, predictions))
print("Coefficients:", np.round(model.coef_, 3))
print("Intercept   : %.2f" % model.intercept_)

joblib.dump(model, "model.pkl")
print("Model saved to model.pkl")