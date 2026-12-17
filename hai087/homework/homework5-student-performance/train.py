"""Train a simple student performance model and save it to model.pkl."""
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# Synthetic training data: hours studied per day, attendance (%), previous exam score
rng = np.random.default_rng(42)
n = 500
hours = rng.uniform(0, 10, n)
attendance = rng.uniform(40, 100, n)
previous = rng.uniform(30, 100, n)

# A student passes when their underlying score reaches 70 (with some random noise)
score = 5 * hours + 0.3 * attendance + 0.4 * previous + rng.normal(0, 5, n)
passed = (score >= 70).astype(int)

X = np.column_stack([hours, attendance, previous])
X_train, X_test, y_train, y_test = train_test_split(
    X, passed, test_size=0.2, random_state=42
)

model = make_pipeline(StandardScaler(), LogisticRegression())
model.fit(X_train, y_train)

accuracy = accuracy_score(y_test, model.predict(X_test))
print(f"Model trained. Test accuracy: {accuracy:.2%}")

joblib.dump(model, "model.pkl")
print("Saved model to model.pkl")
