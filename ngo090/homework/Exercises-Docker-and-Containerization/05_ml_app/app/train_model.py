from pathlib import Path

import joblib
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


texts = [
    "I love this product",
    "This is excellent",
    "I am very happy",
    "The service is wonderful",
    "This is amazing",
    "I hate this product",
    "This is terrible",
    "I am very disappointed",
    "The service is horrible",
    "This is the worst",
]

labels = [
    "positive",
    "positive",
    "positive",
    "positive",
    "positive",
    "negative",
    "negative",
    "negative",
    "negative",
    "negative",
]


model = Pipeline([
    ("vectorizer", CountVectorizer()),
    ("classifier", LogisticRegression()),
])

model.fit(texts, labels)

model_path = Path(__file__).parent / "model.joblib"
joblib.dump(model, model_path)

print(f"Model saved to {model_path}")