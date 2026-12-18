"""Build a small regression model from reproducible synthetic examples."""

import json
import random
from pathlib import Path

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

SEED = 85
FEATURES = ["hours", "attendance", "coursework", "previous"]
MODEL_PATH = Path(__file__).with_name("model.json")


def examples():
    """Generate fictitious weekly hours, attendance, two grades, and final scores."""
    rng = random.Random(SEED)
    for _ in range(480):
        hours = rng.randint(0, 30)
        attendance = rng.randint(0, 100)
        coursework = rng.randint(0, 100)
        previous = rng.randint(0, 100)
        score = (
            3 + 0.65 * hours + 0.15 * attendance
            + 0.28 * coursework + 0.36 * previous + rng.gauss(0, 4)
        )
        yield [hours, attendance, coursework, previous], round(max(0, min(100, score)), 1)


def train():
    features, scores = zip(*examples())
    x_train, x_test, y_train, y_test = train_test_split(
        features, scores, test_size=0.2, random_state=SEED
    )
    model = LinearRegression().fit(x_train, y_train)
    estimates = model.predict(x_test).clip(0, 100)
    return {
        "algorithm": "Linear regression",
        "source": "Synthetic",
        "seed": SEED,
        "training_rows": len(x_train),
        "test_rows": len(x_test),
        "mae": round(float(mean_absolute_error(y_test, estimates)), 2),
        "intercept": round(float(model.intercept_), 10),
        "coefficients": {
            key: round(float(coef), 10) for key, coef in zip(FEATURES, model.coef_)
        },
    }


if __name__ == "__main__":
    result = train()
    MODEL_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {MODEL_PATH.name}. Test mean absolute error: {result['mae']} points.")
