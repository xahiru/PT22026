"""Shared logic: load data, train candidates, and serve predictions."""
from __future__ import annotations

import csv
import json
import os
from pathlib import Path

import joblib

BASE = Path(os.environ.get("APP_HOME", Path(__file__).resolve().parent))
MODEL_DIR = Path(os.environ.get("MODEL_DIR", BASE / "model"))
MODEL_FILE = MODEL_DIR / "spam_model.joblib"
METRICS_FILE = MODEL_DIR / "metrics.json"

# files we look for in data/ (first match wins)
DATA_CANDIDATES = ["sms.tsv", "SMSSpamCollection", "SMSSpamCollection.txt", "spam.csv", "spam.tsv"]


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def load_dataset(path: Path) -> tuple[list[str], list[int]]:
    """Read 'label<TAB>message' files (UCI / sms.tsv) or Kaggle spam.csv (v1,v2).
    Returns (texts, labels) with spam=1, ham=0. Blank rows and exact duplicates are dropped."""
    text = read_text(path)
    if path.suffix.lower() == ".csv":
        rows = list(csv.reader(text.splitlines()))
    else:
        rows = [line.split("\t", 1) for line in text.splitlines() if line.strip()]

    texts, labels, seen = [], [], set()
    for row in rows:
        if len(row) < 2:
            continue
        label = row[0].strip().lower()
        msg = row[1].strip()
        if label not in ("ham", "spam") or not msg or msg in seen:
            continue  # skips a header row, blanks and duplicates
        seen.add(msg)
        texts.append(msg)
        labels.append(1 if label == "spam" else 0)
    return texts, labels


class ModelService:
    """Loads the trained pipeline once and answers prediction requests."""

    def __init__(self) -> None:
        self.pipeline = None
        self.metrics: dict = {}
        self.load()

    def load(self) -> bool:
        if MODEL_FILE.exists():
            self.pipeline = joblib.load(MODEL_FILE)
            if METRICS_FILE.exists():
                self.metrics = json.loads(METRICS_FILE.read_text(encoding="utf-8"))
        return self.pipeline is not None

    @property
    def ready(self) -> bool:
        return self.pipeline is not None

    def predict(self, message: str) -> dict:
        if not self.ready:
            raise RuntimeError("Model file not found. Train it first (see README).")
        spam_prob = float(self.pipeline.predict_proba([message])[0][1])
        label = "spam" if spam_prob >= 0.5 else "ham"
        confidence = spam_prob if label == "spam" else 1.0 - spam_prob
        return {
            "label": label,
            "spam_probability": round(spam_prob, 4),
            "confidence": round(confidence, 4),
        }
