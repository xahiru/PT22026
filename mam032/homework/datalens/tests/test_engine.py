import warnings
from pathlib import Path

import pandas as pd
import pytest

from engine import (
    DataError,
    audit,
    clean,
    numeric_columns,
    read_csv,
    report_payload,
    spreadsheet_safe,
)


def csv_file(tmp_path, text):
    p = tmp_path / "data.csv"
    p.write_text(text, encoding="utf-8")
    return p


def test_sample_audit_and_cleaning_leave_input_unchanged():
    df = read_csv(Path(__file__).resolve().parents[1] / "examples/sales_sample.csv")
    original = df.copy(deep=True)
    before = audit(df)
    assert (before["rows"], before["columns"], before["duplicates"]) == (246, 6, 6)
    assert before["missing"] == 12
    assert before["counts"]["Numeric mismatches"] == 4
    result, log = clean(df, numeric_fill="Median", text_fill=True, invalid_numeric=True)
    pd.testing.assert_frame_equal(df, original)
    after = audit(result)
    assert after["duplicates"] == 0 and after["missing"] == 0
    assert len(result) == 240
    assert "24900.00" in set(result["revenue"])  # Outliers are never removed automatically.
    assert report_payload(before, after, log)["before"]["rows"] == 246


@pytest.mark.parametrize(
    "text",
    [
        "",
        "a,b\n",
        "a,a\n1,2\n",
        "a, A\n1,2\n",
        ",b\n1,2\n",
        "a,b\n1,2,3\n",
        'a,b\n"unclosed,2',
    ],
)
def test_rejects_unusable_csv(tmp_path, text):
    with pytest.raises(DataError):
        read_csv(csv_file(tmp_path, text))


@pytest.mark.parametrize("sep", [",", ";", "\t", "|"])
def test_delimiters_quoted_fields_and_identifiers(tmp_path, sep):
    p = csv_file(tmp_path, f'customer_id{sep}name\n0012{sep}"  Alex, Jr  "\n')
    df = read_csv(p)
    assert df.iloc[0, 0] == "0012"
    assert df.iloc[0, 1] == "  Alex, Jr  "


def test_na_is_a_literal_value_not_silently_missing(tmp_path):
    df = read_csv(csv_file(tmp_path, "region,value\nNA,1\nNULL,2\n,3\n"))
    assert df["region"].tolist() == ["NA", "NULL", ""]
    assert audit(df)["missing"] == 1


def test_non_utf8_rejected(tmp_path):
    p = tmp_path / "latin.csv"
    p.write_bytes(b"name\n\xff\n")
    with pytest.raises(DataError, match="UTF-8"):
        read_csv(p)


def test_duplicate_removal_happens_after_trimming():
    df = pd.DataFrame({"name": [" Alex", "Alex", "Other"]})
    result, _ = clean(df)
    assert result.name.tolist() == ["Alex", "Other"]


def test_numeric_candidates_preserve_identifiers_and_do_not_misclassify_text():
    df = pd.DataFrame(
        {
            "customer_id": ["001", "002", "003", "004", "005"],
            "value": ["1", "2", "3", "4", "oops"],
            "mixed": ["A", "B", "1", "2", "C"],
        }
    )
    assert numeric_columns(df) == ["value"]
    assert audit(df)["counts"]["Numeric mismatches"] == 1


def test_empty_records_and_all_removed_plan():
    df = pd.DataFrame({"a": ["", "  "], "b": ["", ""]})
    with pytest.raises(DataError, match="every record"):
        clean(df, drop_empty=True)


def test_noop_plan_preserves_every_cell():
    df = pd.DataFrame({"id": ["001", "001"], "value": [" 2 ", ""]})
    result, _ = clean(df, trim=False, deduplicate=False)
    pd.testing.assert_frame_equal(df, result)


def test_spreadsheet_protection_preserves_numeric_negatives():
    df = pd.DataFrame({"value": ["=1+1", " +cmd", "@SUM(1)", "-cmd", "-12.5", "0012"]})
    protected, count = spreadsheet_safe(df)
    assert count == 4
    assert protected.value.tolist() == [
        "'=1+1",
        "' +cmd",
        "'@SUM(1)",
        "'-cmd",
        "-12.5",
        "0012",
    ]
    assert df.iloc[0, 0] == "=1+1"


def test_issue_table_is_bounded_but_counts_cover_whole_input():
    df = pd.DataFrame({"empty": [""] * 3000, "id": [str(x) for x in range(3000)]})
    a = audit(df)
    assert a["counts"]["Missing values"] == 3000
    assert len(a["issues"]) <= 2000
    assert a["issue_list_truncated"]


def test_finite_numeric_imputation_only():
    df = pd.DataFrame({"amount": ["1", "2", "3", "4", "inf", ""]})
    fixed, _ = clean(df, invalid_numeric=True, numeric_fill="Median", deduplicate=False)
    assert fixed.amount.tolist() == ["1", "2", "3", "4", "2.5", "2.5"]


def test_formula_headers_are_protected_without_colliding():
    frame = pd.DataFrame({"=1": ["safe"], "'=1": ["safe"]})
    exported, count = spreadsheet_safe(frame)
    assert count == 1
    assert exported.columns.tolist() == ["'=1", "'=1 [2]"]
    assert frame.columns.tolist() == ["=1", "'=1"]


def test_bom_and_multiline_quoted_cells(tmp_path):
    frame = read_csv(csv_file(tmp_path, '\ufeffname,note\nAlex,"first line\nsecond line"\n'))
    assert frame.columns.tolist() == ["name", "note"]
    assert frame.at[0, "note"] == "first line\nsecond line"


def test_file_size_limit(tmp_path, monkeypatch):
    import engine

    monkeypatch.setattr(engine, "MAX_BYTES", 5)
    with pytest.raises(DataError, match="smaller than"):
        read_csv(csv_file(tmp_path, "a,b\n1,2\n"))


def test_record_limit_and_column_limit(tmp_path, monkeypatch):
    import engine

    monkeypatch.setattr(engine, "MAX_ROWS", 1)
    with pytest.raises(DataError, match="records"):
        read_csv(csv_file(tmp_path, "a,b\n1,2\n3,4\n"))
    monkeypatch.setattr(engine, "MAX_COLUMNS", 1)
    with pytest.raises(DataError, match="columns"):
        read_csv(csv_file(tmp_path, "a,b\n1,2\n"))


def test_deduplication_includes_repeats_created_by_imputation():
    frame = pd.DataFrame({"amount": ["1", "2", "3", ""]})
    cleaned, log = clean(frame, numeric_fill="Median")
    assert cleaned.amount.tolist() == ["1", "2", "3"]
    assert audit(cleaned)["duplicates"] == 0
    assert log[-1]["affected"] == 1
    assert frame.amount.tolist() == ["1", "2", "3", ""]


@pytest.mark.parametrize(
    "name", ["UserID", "customerId", "customer-id", "OrderID", "userid", "CUSTOMERID"]
)
def test_camel_case_and_hyphenated_identifiers_do_not_receive_medians(name):
    frame = pd.DataFrame({name: ["001", "002", "003", ""]})
    assert numeric_columns(frame) == []
    cleaned, _ = clean(frame, numeric_fill="Median")
    assert cleaned[name].tolist() == frame[name].tolist()


def test_large_finite_values_do_not_overflow_imputation_or_outlier_checks():
    frame = pd.DataFrame({"amount": ["1e308"] * 8 + [""]})
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        inspected = audit(frame)
        cleaned, _ = clean(frame, numeric_fill="Median", deduplicate=False)
    assert inspected["missing"] == 1
    assert float(cleaned.amount.iloc[-1]) == pytest.approx(1e308)
