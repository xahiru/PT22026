"""Train the spam classifier and save model/spam_model.joblib + model/metrics.json.

Usage (inside the container, with data/ and model/ mounted):
    python train.py
Options:
    --data PATH   a data file or a folder (default: <APP_HOME>/data)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import joblib
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from spam_model import BASE, DATA_CANDIDATES, METRICS_FILE, MODEL_DIR, MODEL_FILE, load_dataset

SEED = 42


def find_data(arg: str | None) -> tuple[Path, bool]:
    """Return (file, is_demo). Falls back to the tiny demo file only if no real dataset exists."""
    target = Path(arg) if arg else BASE / "data"
    if target.is_file():
        return target, False
    for name in DATA_CANDIDATES:
        if (target / name).exists():
            return target / name, False
    demo = target / "sample_messages.tsv"
    if demo.exists():
        return demo, True
    sys.exit(f"No dataset found in {target}. Put sms.tsv (or SMSSpamCollection) there - see README.")


def tfidf() -> TfidfVectorizer:
    return TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True, min_df=1)


def candidates() -> dict[str, Pipeline]:
    return {
        "naive_bayes": Pipeline([("tfidf", tfidf()), ("clf", MultinomialNB(alpha=0.1))]),
        "logistic_regression": Pipeline(
            [("tfidf", tfidf()), ("clf", LogisticRegression(C=10, class_weight="balanced", max_iter=1000))]
        ),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=None)
    args = ap.parse_args()

    data_file, demo = find_data(args.data)
    texts, labels = load_dataset(data_file)
    n_spam = sum(labels)
    print(f"Dataset: {data_file.name}  messages={len(texts)}  spam={n_spam}  ham={len(texts) - n_spam}")
    if demo:
        print("WARNING: real dataset not found - training on the tiny DEMO file. Results are NOT meaningful.")

    x_tr, x_te, y_tr, y_te = train_test_split(texts, labels, test_size=0.2, stratify=labels, random_state=SEED)

    # choose the model type with 5-fold cross-validation on the TRAINING part only
    cv_f1 = {}
    for name, pipe in candidates().items():
        cv_f1[name] = float(cross_val_score(pipe, x_tr, y_tr, cv=5, scoring="f1").mean())
        print(f"  cross-validated spam F1  {name:20s} {cv_f1[name]:.4f}")
    best = max(cv_f1, key=cv_f1.get)
    print(f"Chosen model: {best}")

    model = candidates()[best].fit(x_tr, y_tr)
    pred = model.predict(x_te)
    tn, fp, fn, tp = confusion_matrix(y_te, pred).ravel()
    test = {
        "accuracy": round(float(accuracy_score(y_te, pred)), 4),
        "precision_spam": round(float(precision_score(y_te, pred)), 4),
        "recall_spam": round(float(recall_score(y_te, pred)), 4),
        "f1_spam": round(float(f1_score(y_te, pred)), 4),
        "confusion_matrix": {"true_ham_pred_ham": int(tn), "true_ham_pred_spam": int(fp),
                             "true_spam_pred_ham": int(fn), "true_spam_pred_spam": int(tp)},
    }
    print("\nHold-out test results")
    print(classification_report(y_te, pred, target_names=["ham", "spam"], digits=4))
    print("Confusion matrix [[TN FP] [FN TP]]:", [[int(tn), int(fp)], [int(fn), int(tp)]])

    # final model: refit on ALL data so the deployed model uses every message
    final = candidates()[best].fit(texts, labels)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(final, MODEL_FILE)
    metrics = {
        "dataset": data_file.name,
        "demo_data_only": demo,
        "messages": len(texts), "spam": n_spam, "ham": len(texts) - n_spam,
        "train_size": len(x_tr), "test_size": len(x_te),
        "model": best, "cv_f1_spam": {k: round(v, 4) for k, v in cv_f1.items()},
        "test": test,
        "sklearn_version": sklearn.__version__,
        "trained_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
    }
    METRICS_FILE.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"\nSaved {MODEL_FILE} and {METRICS_FILE}")


if __name__ == "__main__":
    main()
