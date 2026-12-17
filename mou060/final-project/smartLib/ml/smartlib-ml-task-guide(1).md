# SmartLib — Machine Learning Developer Task Guide

## 1. Project Overview

**Project Name:** SmartLib — Intelligent Library Management System

**Your Role:** Machine Learning Developer

**Technologies:**
- Python
- Pandas
- NumPy
- Scikit-learn
- TF-IDF
- Logistic Regression
- FastAPI
- Joblib
- Docker

SmartLib is a web-based library management system. One of its intelligent features is predicting a book's genre using its title and description.

Your responsibility is to develop a real Machine Learning model, train and evaluate it using a suitable dataset, expose it through a REST API, and integrate it with the main application through the backend developer.

**Important:** The project requires a meaningful ML component with actual inference and evaluation. A hardcoded prediction or a manually selected genre does not satisfy this objective.

---

## 2. Your Main Objectives

You must:

1. Find a suitable public dataset.
2. Inspect and understand the dataset.
3. Clean and preprocess the text.
4. Explore the genre distribution.
5. Train a Machine Learning classification model.
6. Evaluate the model using a held-out test set.
7. Save the trained model.
8. Build a FastAPI inference service.
9. Integrate the service with the Spring Boot backend.
10. Prepare a Dockerfile for the ML service.
11. Document the methodology, results, and limitations.

---

## 3. ML Feature: Book Genre Prediction

### Problem Definition

Build a text-classification model that predicts a book's genre from its title and description.

**Input:**
- Book title.
- Book description.

**Output:**
- Predicted genre.
- Optional confidence score, if the model provides a meaningful probability estimate.

Example:

Input:

```json
{
  "title": "The Lost Kingdom",
  "description": "A young explorer discovers an ancient kingdom..."
}
```

Possible output:

```json
{
  "predicted_genre": "Fantasy",
  "confidence": 0.87
}
```

This is an illustrative example, not a guaranteed prediction or a required dataset label.

The actual available genres must come from the dataset you select.

---

## 4. Dataset Selection

Find a public dataset containing book information and genre or category labels.

Possible places to investigate:

- Kaggle book datasets.
- Hugging Face datasets.
- Public book metadata datasets.
- Other legitimate open datasets with book descriptions and genre labels.

### Dataset requirements

Prefer a dataset containing:

| Column | Purpose |
|---|---|
| Title | Book title |
| Description | Text used for prediction |
| Genre | Target classification label |

Before selecting a dataset:

1. Check its source.
2. Check its license and usage conditions.
3. Inspect its columns.
4. Check missing values.
5. Check duplicate records.
6. Examine genre labels.
7. Check how many examples each genre contains.

**Important:** Do not invent genre labels, create fake records, or report fabricated evaluation metrics.

If the dataset has categories rather than clean genre labels, explain how you map them into genres and document that mapping. Do not silently treat unrelated categories as equivalent.

Save the dataset source and preprocessing decisions in your documentation.

---

## 5. Data Preprocessing

Prepare the dataset before training.

Suggested steps:

1. Remove records with missing titles or unusable text.
2. Handle missing descriptions.
3. Remove duplicate records where appropriate.
4. Normalize text consistently.
5. Combine title and description into one input feature.
6. Inspect the number of examples per genre.
7. Decide how to handle very rare classes and document the decision.

Example:

```python
df["text"] = (
    df["title"].fillna("") + " " +
    df["description"].fillna("")
)
```

The target column should contain the actual genre label.

Avoid removing too many records without explaining why.

---

## 6. Model Development

Start with a simple, explainable baseline.

### Recommended model

**TF-IDF + Logistic Regression**

Why this approach?

- Suitable for text classification.
- Relatively fast to train.
- Works well as a baseline.
- Easy to explain in the technical report.
- Supports probability estimates when configured appropriately.

### Suggested pipeline

```python
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=10000,
            ngram_range=(1, 2),
            stop_words="english"
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        )
    )
])
```

You may adjust the parameters based on your dataset.

Do not claim that this model is automatically the best. Evaluate it and explain your choices.

### Training and testing

Use a train/test split, for example:

- 80% training data.
- 20% testing data.

Use stratification when the class distribution allows it.

Fit the vectorizer and classifier only on the training data. Using the complete dataset to fit preprocessing before the split can cause data leakage.

Also check for duplicate or near-duplicate book records across training and testing sets. Where possible, prevent the same book from appearing in both sets.

Example:

```python
from sklearn.model_selection import train_test_split

X = df["text"]
y = df["genre"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model.fit(X_train, y_train)
```

If stratification is impossible because of very rare classes, explain the issue and choose an appropriate alternative.

---

## 7. Model Evaluation

Evaluate your model using actual test-set predictions.

Required metrics:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- Confusion matrix.

For a multi-class classification problem, report macro and weighted averages where appropriate. Macro F1 is especially useful when genres are imbalanced.

Example:

```python
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

y_pred = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, y_pred))

print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0
    )
)

print(confusion_matrix(y_test, y_pred))
```

### Evaluation deliverables

Save:

1. Classification report.
2. Confusion matrix image.
3. Accuracy result.
4. Precision, recall, and F1 results.
5. Dataset size and class distribution.
6. Train/test split details.

Explain which genres are predicted well and which ones are difficult.

Do not report only accuracy. A model may have high accuracy while performing poorly on less frequent genres.

---

## 8. Save the Trained Model

Save the complete fitted pipeline using Joblib.

```python
import joblib

joblib.dump(model, "book_genre_model.joblib")
```

The saved artifact should contain both the fitted TF-IDF vectorizer and the trained classifier.

Do not train the model every time the API receives a request.

Train it separately, save the model, and load it once when the FastAPI application starts.

Document the dataset source, model version, and training process so the result can be reproduced.

---

## 9. Build the FastAPI Service

The ML service must expose an API that the Spring Boot backend can call.

### Suggested project structure

```text
ml-service/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   └── predictor.py
│
├── models/
│   └── book_genre_model.joblib
│
├── training/
│   ├── train.py
│   ├── evaluate.py
│   └── preprocess.py
│
├── dataset/
│
├── tests/
│
├── requirements.txt
├── Dockerfile
└── README.md
```

Keep large datasets and generated artifacts out of Git when necessary. If the trained model is too large for the repository, coordinate an artifact-sharing method with the group leader.

### Required endpoints

#### A. Health Check

```http
GET /health
```

Example:

```json
{
  "status": "healthy",
  "model_loaded": true
}
```

The service should not report healthy inference readiness if the model failed to load.

#### B. Genre Prediction

```http
POST /predict
```

Request:

```json
{
  "title": "The Lost Kingdom",
  "description": "A young explorer discovers an ancient kingdom..."
}
```

Response:

```json
{
  "predicted_genre": "Fantasy",
  "confidence": 0.87
}
```

The `confidence` field is optional. Include it only if the selected model provides a suitable probability estimate. Explain that it is a model score, not a guarantee that the prediction is correct.

---

## 10. FastAPI Implementation

Example prediction logic:

```python
import joblib

MODEL_PATH = "models/book_genre_model.joblib"

model = joblib.load(MODEL_PATH)


def predict_genre(title: str, description: str):
    text = f"{title} {description}".strip()

    if not text:
        raise ValueError("Title or description is required.")

    predicted_genre = model.predict([text])[0]

    result = {
        "predicted_genre": str(predicted_genre)
    }

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba([text])[0]
        result["confidence"] = float(max(probabilities))

    return result
```

Build the FastAPI endpoints around this function.

Add input validation, meaningful HTTP error responses, and tests.

Load the model once when the service starts, not once per prediction request.

---

## 11. Integration with the Backend Developer

The Spring Boot backend will communicate with your FastAPI service.

Proposed internal service URL:

```text
http://ml-service:8000
```

Proposed endpoint:

```text
POST /predict
```

The backend developer and you must agree on:

- Exact endpoint path.
- Request field names.
- Response field names.
- Whether confidence is returned.
- Error response format.
- Timeout expectations.

The backend should expose the prediction functionality to the React frontend. The frontend should not call your ML service directly.

Test the service independently first, then test it through the Spring Boot backend.

---

## 12. Docker Preparation

The group leader owns the root `docker-compose.yml`.

Your responsibility is to provide an ML-service Dockerfile that works with the team's Compose setup.

Requirements:

- Use a suitable Python base image.
- Install dependencies from `requirements.txt`.
- Include the required application code and model artifact.
- Run FastAPI using Uvicorn.
- Listen on `0.0.0.0`.
- Use port `8000`.

Example command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Inside Docker Compose, the backend should reach your service using:

```text
http://ml-service:8000
```

Do not use `localhost` as the hostname for backend-to-ML communication inside separate containers.

Coordinate with the group leader about:

- Model artifact location.
- Container name.
- Port.
- Health-check behavior.
- Environment variables.
- Dataset and model storage requirements.

---

## 13. Testing Requirements

Test the following:

### Dataset and Model
- Dataset loads correctly.
- Preprocessing handles missing values.
- Duplicate records are checked.
- Training completes successfully.
- Evaluation metrics are generated.
- The saved model can be loaded.
- Predictions use the saved pipeline.

### FastAPI
- Health endpoint works.
- Valid prediction request works.
- Empty or invalid input is rejected.
- Model-loading failure is handled.
- Prediction response follows the agreed schema.

### Integration
- Spring Boot can call the ML service.
- The backend receives the prediction.
- The frontend receives the result through the backend.
- The system handles ML-service downtime without crashing.

---

## 14. GitHub Workflow

Create your own branch:

```bash
git checkout -b feature/ml-model
```

Use meaningful commits:

```bash
git add .
git commit -m "feat(ml): add book genre dataset preprocessing"
git commit -m "feat(ml): train TF-IDF genre classifier"
git commit -m "feat(ml): add model evaluation"
git commit -m "feat(ml): implement FastAPI prediction service"
git commit -m "feat(ml): add Dockerfile and tests"
```

Push your branch:

```bash
git push origin feature/ml-model
```

Open a Pull Request into the agreed integration branch.

Coordinate the API contract with the backend developer before merging.

Do not commit:
- Virtual environments.
- Cache folders.
- Unnecessary dataset copies.
- Secrets.
- Temporary training files.

---

## 15. Instructions for Your AI Coding Agent

Give this guide to your AI coding agent with the following prompt:

> You are the Machine Learning Developer for SmartLib.
>
> Read this complete task guide before making any changes.
>
> First inspect the repository, Python version, existing ML code, and shared API documentation.
>
> Your task is to implement a real book genre prediction system using book titles and descriptions.
>
> Find and inspect a suitable public dataset. Verify its columns, labels, license, missing values, duplicate records, and class distribution. Do not fabricate data, labels, or evaluation results.
>
> Implement preprocessing and train a TF-IDF plus Logistic Regression baseline. Split the data before fitting preprocessing components, avoid data leakage, and use appropriate stratification when possible.
>
> Evaluate the trained model using accuracy, precision, recall, F1-score, and a confusion matrix. Save the actual results and explain the limitations.
>
> Save the complete fitted pipeline using Joblib. Load it once in the FastAPI service rather than retraining on every request.
>
> Implement `/health` and `/predict` endpoints. Follow the request and response schema agreed with the Spring Boot developer. Do not silently change field names.
>
> Implement input validation, error handling, and tests.
>
> Prepare `requirements.txt`, a Dockerfile, and an ML-service README.
>
> Do not implement React frontend code, Spring Boot backend code, or the root docker-compose.yml. The group leader owns the root Docker Compose configuration.
>
> Make sure the service listens on `0.0.0.0:8000` and can be reached from the backend through the Compose service hostname `ml-service`.
>
> Run the tests and verify actual predictions using the saved model.
>
> Finally, provide a report containing:
> - Dataset source and license.
> - Dataset structure and size.
> - Preprocessing steps.
> - Genre labels and class distribution.
> - Model architecture and parameters.
> - Train/test split methodology.
> - Actual evaluation metrics.
> - Confusion matrix.
> - FastAPI endpoints and schemas.
> - Docker configuration.
> - Integration requirements.
> - Known limitations and remaining issues.
>
> Never claim that a model, metric, test, or integration works unless you have actually verified it.

---

## 16. Final Deliverables

Before declaring your work complete, submit:

1. Dataset source and documentation.
2. Preprocessing code.
3. Model training code.
4. Saved trained model.
5. Evaluation metrics.
6. Confusion matrix.
7. FastAPI application.
8. API documentation.
9. `requirements.txt`.
10. ML-service Dockerfile.
11. Tests.
12. Individual technical report explaining your ML contribution.

**Important:** You must understand and be able to explain the dataset, TF-IDF, classification algorithm, training process, evaluation metrics, and how the backend uses your model to generate predictions.
