import json

from training.train import ROOT, prepare


def test_filter_and_duplicate_handling():
    row = ["1", "", "Title", "", "", '{"x":"Mystery"}', "A plot summary"]
    texts, labels, audit = prepare([
        row, ["2", "", "Title (novel)", "", "", row[5], "Another summary"],
        [*row[:6], ""], [*row[:5], '{"x":"Mystery","y":"Fantasy"}', row[6]],
    ])
    assert texts == ["Title A plot summary"]
    assert labels == ["Mystery"]
    assert audit["filter_counts"] == {
        "source_rows": 4, "missing_text": 1, "multiple_target_tags": 1, "duplicate_candidates": 1
    }


def test_saved_evaluation_accounts_for_every_test_book():
    data = json.loads((ROOT / "reports/evaluation.json").read_text())
    for label, row in zip(data["matrix_labels"], data["confusion_matrix"], strict=True):
        assert sum(row) == data["test_counts"][label]
        assert data["retained_counts"][label] == data["train_counts"][label] + sum(row)
