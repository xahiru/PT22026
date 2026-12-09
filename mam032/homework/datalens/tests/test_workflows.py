import json
import warnings
from pathlib import Path

import pandas as pd

from app import SAMPLE, apply_plan, load_dataset, reset_workspace


def test_export_matches_the_reviewed_plan_and_keeps_original():
    state = load_dataset(SAMPLE)[0]
    before = state["original"].copy(deep=True)
    output = apply_plan(state, True, True, False, "Median", True, True, True)
    cleaned_state, _, preview, changes, csv_path, report_path, _ = output
    exported = pd.read_csv(csv_path["value"], dtype=str, keep_default_na=False)
    report = json.loads(Path(report_path["value"]).read_text())
    assert csv_path["interactive"] is report_path["interactive"] is True
    assert len(exported) == 240
    assert report["after"]["missing"] == 0
    assert report["before"]["missing"] == 12
    assert cleaned_state["cleaned"].shape == (240, 6)
    assert len(preview) == 150
    assert not changes.empty
    pd.testing.assert_frame_equal(before, state["original"])


def test_sessions_and_exports_are_separate():
    a, b = load_dataset(SAMPLE)[0], load_dataset(SAMPLE)[0]
    out_a = apply_plan(a, True, True, False, "Keep missing", False, False, True)
    out_b = apply_plan(b, False, False, False, "Keep missing", False, False, True)
    assert out_a[4]["value"] != out_b[4]["value"]
    assert out_a[0]["cleaned"].shape[0] == 240
    assert out_b[0]["cleaned"].shape[0] == 246
    assert b["cleaned"] is None


def test_clear_resets_dataset_and_downloads():
    outputs = reset_workspace()
    assert len(outputs) == len(load_dataset(SAMPLE)) == 22
    assert outputs[0] is None
    assert all(update["value"] is None for update in outputs[11:13])
    assert all(update["interactive"] is False for update in outputs[11:13])
    assert outputs[10]["interactive"] is False


def test_optional_numeric_summary_local_fallback_is_descriptive():
    from gpu_summary import numeric_summary

    state = {
        "original": pd.DataFrame({"amount": ["1", "2", "3", "4", "bad"]}),
        "audit": {"numeric": ["amount"]},
    }
    table = numeric_summary(state, "amount")
    assert table.loc[table.Statistic.eq("Median"), "Value"].item() == "2.5"
    assert table.loc[table.Statistic.eq("Finite values"), "Value"].item() == "4"
    assert table.Backend.eq("CPU / local pandas fallback").all()


def test_dataset_load_populates_numeric_choices_explicitly():
    outputs = load_dataset(SAMPLE)
    assert outputs[-3]["choices"] == ["quantity", "revenue"]
    assert outputs[-3]["value"] == "quantity"
    assert outputs[-1]["interactive"] is True
    assert reset_workspace()[-1]["interactive"] is False


def test_wide_missingness_chart_shows_top_twelve_and_preserves_full_profile():
    from app import plot_missing
    from engine import audit

    frame = pd.DataFrame({f"column_{i}": ["", str(i)] for i in range(100)})
    inspected = audit(frame)
    figure = plot_missing(inspected)
    assert len(figure.data[0].x) == 12
    assert len(inspected["profile"]) == 100
    assert figure.layout.height >= 12 * 28


def test_complete_dataset_chart_explains_zero_missingness():
    from app import plot_missing
    from engine import audit

    figure = plot_missing(audit(pd.DataFrame({"name": ["Alex", "Sam"]})))
    assert not figure.data
    assert figure.layout.annotations[0].text == "No missing cells detected"


def test_local_numeric_summary_handles_large_finite_numbers():
    from engine import audit
    from gpu_summary import numeric_summary

    frame = pd.DataFrame({"amount": ["1e308"] * 4})
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        result = numeric_summary({"original": frame, "audit": audit(frame)}, "amount")
    assert result.loc[result.Statistic.eq("Mean"), "Value"].item() == "1e+308"


def test_complete_gradio_workspace_can_be_constructed():
    from app import build_app

    workspace = build_app()
    assert workspace.config["components"]
