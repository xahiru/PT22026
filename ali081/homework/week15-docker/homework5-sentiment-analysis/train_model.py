from pathlib import Path

import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


# Small educational training dataset
positive_reviews = [
    "This product is excellent",
    "I love this product",
    "Amazing quality and performance",
    "Very good customer service",
    "I am extremely satisfied",
    "The product works perfectly",
    "Excellent value for money",
    "Highly recommended",
    "Fantastic experience",
    "The quality is wonderful",
    "I really enjoyed using this product",
    "Fast delivery and great quality",
    "This is the best product",
    "Very useful and reliable",
    "I am happy with my purchase",
    "The performance is outstanding",
    "Great design and excellent features",
    "Everything works well",
    "I would buy this again",
    "The product exceeded my expectations",
    "Good quality and affordable price",
    "Easy to use and very helpful",
    "Wonderful product and great service",
    "It is comfortable and beautiful",
    "Excellent battery life",
    "I absolutely love it",
    "The service was amazing",
    "Very impressive performance",
    "A perfect choice",
    "I recommend this to everyone"
]

negative_reviews = [
    "This product is terrible",
    "I hate this product",
    "Very bad quality",
    "The customer service was awful",
    "I am extremely disappointed",
    "The product does not work",
    "A complete waste of money",
    "I do not recommend this product",
    "Worst experience ever",
    "The quality is horrible",
    "I regret buying this product",
    "Slow delivery and poor quality",
    "This is the worst product",
    "Very unreliable and useless",
    "I am unhappy with my purchase",
    "The performance is disappointing",
    "Bad design and poor features",
    "Nothing works properly",
    "I will never buy this again",
    "The product failed my expectations",
    "Poor quality and expensive price",
    "Difficult to use and frustrating",
    "Terrible product and bad service",
    "It is uncomfortable and ugly",
    "Very poor battery life",
    "I absolutely hate it",
    "The service was unacceptable",
    "Very disappointing performance",
    "A horrible choice",
    "The item arrived broken"
]

texts = positive_reviews + negative_reviews

labels = (
    ["Positive"] * len(positive_reviews)
    + ["Negative"] * len(negative_reviews)
)

# Combine text preprocessing and classification
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        LogisticRegression(
            C=10,
            max_iter=1000,
            random_state=42
        )
    )
])

# Train the model
model.fit(texts, labels)

# Save the trained pipeline
model_dir = Path(__file__).resolve().parent / "models"
model_dir.mkdir(exist_ok=True)

model_path = model_dir / "model.joblib"
joblib.dump(model, model_path)

print("Model training completed.")
print(f"Training samples: {len(texts)}")
print(f"Model saved to: {model_path}")

# Basic prediction demonstration
examples = [
    "This product is excellent",
    "This product is terrible"
]

for text in examples:
    prediction = model.predict([text])[0]
    print(f"{text} -> {prediction}")