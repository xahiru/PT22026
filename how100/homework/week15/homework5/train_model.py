import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "enron_spam_data.csv"

MODEL_DIR = BASE_DIR / "model"

MODEL_PATH = MODEL_DIR / "spam_classifier.joblib"


# ==========================================
# MODEL TRAINING FUNCTION
# ==========================================

def train_model():

    print("=" * 55)
    print("          EMAIL SPAM CLASSIFICATION")
    print("=" * 55)

    # STEP 1: Load Dataset

    print("\n[1] Loading Dataset...")

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(
        DATA_PATH,
        encoding="latin-1"
    )

    print("Dataset Loaded Successfully!")
    print("Original Dataset Shape:", df.shape)

    # STEP 2: Validate Dataset Columns

    required_columns = [
        "Subject",
        "Message",
        "Spam/Ham"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing Dataset Columns: {missing_columns}\n"
            f"Available Columns: {list(df.columns)}"
        )

    # STEP 3: Data Cleaning

    print("\n[2] Cleaning Dataset...")

    df["Subject"] = df["Subject"].fillna("").astype(str)

    df["Message"] = df["Message"].fillna("").astype(str)

    df["Spam/Ham"] = (
        df["Spam/Ham"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Combine Subject and Message

    df["Text"] = (
        df["Subject"] + " " + df["Message"]
    )

    # Remove empty messages

    df = df[df["Text"].str.strip() != ""]

    # Keep valid labels only

    df = df[df["Spam/Ham"].isin(["spam", "ham"])]

    if df.empty:
        raise ValueError("No valid email records found.")

    if df["Spam/Ham"].nunique() != 2:
        raise ValueError(
            "Dataset must contain both spam and ham labels."
        )

    print("Data Cleaning Completed!")

    print("Clean Dataset Shape:", df.shape)

    print("\nSpam/Ham Distribution:")

    print(df["Spam/Ham"].value_counts())

    # STEP 4: Prepare Training Data

    print("\n[3] Preparing Training and Testing Data...")

    X = df["Text"]

    y = df["Spam/Ham"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print("Training Emails:", len(X_train))

    print("Testing Emails:", len(X_test))

    # STEP 5: Create Machine Learning Pipeline

    print("\n[4] Creating Machine Learning Pipeline...")

    model = Pipeline([

        (
            "tfidf",
            TfidfVectorizer(
                stop_words="english",
                max_features=10000
            )
        ),

        (
            "classifier",
            MultinomialNB()
        )

    ])

    # STEP 6: Train Model

    print("\n[5] Training Machine Learning Model...")

    model.fit(X_train, y_train)

    print("Model Training Completed!")

    # STEP 7: Model Evaluation

    print("\n[6] Evaluating Model...")

    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    print("\nModel Accuracy:")
    print(f"{accuracy * 100:.2f}%")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")

    print(
        confusion_matrix(
            y_test,
            predictions
        )
    )

    # STEP 8: Save Trained Model

    print("\n[7] Saving Trained Model...")

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        model,
        MODEL_PATH
    )

    print("\nModel Saved Successfully!")

    print("Model Location:", MODEL_PATH)

    print("=" * 55)

    print("       TRAINING COMPLETED SUCCESSFULLY")

    print("=" * 55)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    train_model()