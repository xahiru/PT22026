"""Train from the original seven-column CMU booksummaries.txt file."""
import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from app.main import MODEL
from app.text import book_text

ROOT = MODEL.parents[1]
GENRES = {"Science Fiction", "Fantasy", "Mystery", "Historical novel", "Horror", "Romance novel"}
COLUMNS = ("wikipedia_id", "freebase_id", "title", "author", "date", "genres", "summary")
SOURCE_HASH = "94516c64d1b4ac6b8b397ef106ee598b43d0e5364ffd8305edc945dce04f4305"


def key(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold()))


def prepare(rows):
    texts, labels = [], []
    seen_titles, seen_openings, seen_ids = set(), set(), set()
    counts, source_labels, missing = Counter(), Counter(), Counter()
    for row in rows:
        wiki, _, title, _, _, genres, summary = row
        counts["source_rows"] += 1
        missing.update(name for name, value in zip(COLUMNS, row) if not value.strip())
        tags = set(json.loads(genres or "{}").values())
        source_labels.update(tags)
        selected = GENRES & tags
        if not title.strip() or not summary.strip():
            counts["missing_text"] += 1
            continue
        if len(selected) != 1:
            counts["multiple_target_tags" if selected else "no_target_tag"] += 1
            continue
        title_key = key(re.sub(r"\s*\([^()]*\)\s*$", "", title))
        opening = " ".join(key(summary).split()[:40])
        duplicate = wiki in seen_ids or title_key in seen_titles or opening in seen_openings
        seen_ids.add(wiki)
        seen_titles.add(title_key)
        seen_openings.add(opening)
        if duplicate:
            counts["duplicate_candidates"] += 1
            continue
        texts.append(book_text(title, summary))
        labels.append(selected.pop())
    audit = {"filter_counts": counts, "missing": {c: missing[c] for c in COLUMNS},
             "raw_tag_counts": source_labels, "retained_counts": Counter(labels)}
    return texts, labels, audit


def train(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("Unexpected dataset SHA-256. Check the download against the README.")
    with path.open(encoding="utf-8", newline="") as source:
        texts, labels, audit = prepare(csv.reader(source, delimiter="\t", quoting=csv.QUOTE_NONE))
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    model = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=10000, ngram_range=(1, 2), stop_words="english",
                                   sublinear_tf=True)),
        ("classifier", LogisticRegression(class_weight="balanced", max_iter=1000)),
    ])
    model.fit(x_train, y_train)
    predicted = model.predict(x_test)
    classes = model.classes_.tolist()
    matrix = confusion_matrix(y_test, predicted, labels=classes)
    audit.update(
        source_sha256=SOURCE_HASH, train_counts=Counter(y_train), test_counts=Counter(y_test),
        report=classification_report(y_test, predicted, output_dict=True, zero_division=0),
        matrix_labels=classes, confusion_matrix=matrix.tolist(),
    )
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "evaluation.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    fig, ax = plt.subplots(figsize=(8, 6))
    ConfusionMatrixDisplay(matrix, display_labels=classes).plot(
        ax=ax, cmap="Blues", xticks_rotation=35, colorbar=False
    )
    ax.set_title("SmartLib genre predictions on held-out books")
    fig.tight_layout()
    fig.savefig(reports / "confusion_matrix.png", dpi=150)
    plt.close(fig)
    MODEL.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL, compress=3)
    print(classification_report(y_test, predicted, digits=3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, default=ROOT / "dataset/booksummaries.txt", nargs="?")
    train(parser.parse_args().source)
