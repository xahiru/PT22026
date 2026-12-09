"""Deterministic CSV auditing. Input records remain unchanged until a plan is applied."""

from __future__ import annotations

import csv
import io
import re
from pathlib import Path

import pandas as pd

MAX_BYTES = 8 * 1024 * 1024
MAX_ROWS = 25_000
MAX_COLUMNS = 100
ISSUE_TYPES = [
    "Missing values",
    "Duplicate records",
    "Numeric mismatches",
    "Outliers",
    "Extra whitespace",
]


class DataError(ValueError):
    """An input error that can be shown directly to the user."""


def read_csv(path: str | Path) -> pd.DataFrame:
    source = Path(path)
    if source.stat().st_size > MAX_BYTES:
        raise DataError("Choose a CSV smaller than 8 MB.")
    try:
        text = source.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DataError("Save the file as CSV UTF-8, then upload it again.") from exc
    if "\x00" in text:
        raise DataError("This file contains binary data. Choose a UTF-8 CSV.")
    if not text.strip():
        raise DataError("This CSV is empty. Add a header and at least one record.")
    try:
        dialect = csv.Sniffer().sniff(text[:10000], delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    try:
        rows = csv.reader(io.StringIO(text, newline=""), dialect=dialect, strict=True)
        header = next(rows)
        if not header or any(not name.strip() for name in header):
            raise DataError("Every column needs a non-empty name.")
        if len(header) > MAX_COLUMNS:
            raise DataError("Use a CSV with no more than 100 columns.")
        if len({name.strip().casefold() for name in header}) != len(header):
            raise DataError("Column names must be unique, including after trimming spaces.")
        records = []
        for number, row in enumerate(rows, 1):
            if not row:
                continue
            if len(row) != len(header):
                raise DataError(
                    f"Record {number} has {len(row)} fields; expected {len(header)}. Check its delimiter or quotes."
                )
            records.append(row)
            if len(records) > MAX_ROWS:
                raise DataError("This demo accepts up to 25,000 records.")
    except (csv.Error, StopIteration) as exc:
        raise DataError("The CSV has malformed quotes or no readable header.") from exc
    if not records:
        raise DataError("Add at least one record below the CSV header.")
    return pd.DataFrame(records, columns=header, dtype=str)


def missing_mask(df: pd.DataFrame) -> pd.DataFrame:
    return df.apply(lambda col: col.fillna("").astype(str).str.strip().eq(""))


def numeric_columns(df: pd.DataFrame) -> list[str]:
    candidates = []
    missing = missing_mask(df)
    for name in df.columns:
        # Identifiers and phone/postal fields must retain leading zeroes and text.
        normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", str(name))
        if re.search(
            r"(^id$|[_\s-]id$|identifier|sku|postal|zip|phone|account|"
            r"^(?:user|customer|order|transaction|product|record|employee|student|member|session|client)id$)",
            normalized,
            re.I,
        ):
            continue
        values = df.loc[~missing[name], name].astype(str).str.strip()
        parsed = pd.to_numeric(values, errors="coerce")
        if len(values) >= 3 and parsed.notna().mean() >= 0.8:
            candidates.append(name)
    return candidates


def audit(df: pd.DataFrame) -> dict:
    missing = missing_mask(df)
    numeric = numeric_columns(df)
    issues = []
    counts = dict.fromkeys(ISSUE_TYPES, 0)

    def add(mask, kind, column, detail):
        indices = mask[mask].index
        counts[kind] += len(indices)
        # Full counts are computed; the issue browser is bounded for responsiveness.
        for i in indices[:500]:
            if len(issues) < 2000:
                issues.append(
                    {
                        "Record": int(i) + 1,
                        "Issue": kind,
                        "Column": column,
                        "Value": str(df.at[i, column]) if column in df else "Repeated record",
                        "Details": detail,
                    }
                )

    for name in df.columns:
        add(missing[name], "Missing values", name, "Empty or whitespace-only cell.")
        whitespace = df[name].astype(str).ne(df[name].astype(str).str.strip()) & ~missing[name]
        add(whitespace, "Extra whitespace", name, "Leading or trailing spaces.")
        if name in numeric:
            values = pd.to_numeric(df[name].astype(str).str.strip(), errors="coerce")
            invalid = values.isna() & ~missing[name]
            # Infinite values cannot support numeric summaries or median imputation.
            invalid |= values.isin([float("inf"), float("-inf")])
            add(
                invalid,
                "Numeric mismatches",
                name,
                "Most values in this column are numeric; review this value.",
            )
            finite = values.mask(invalid).dropna()
            if len(finite) >= 8:
                # Scaling avoids overflow when valid finite values approach float limits.
                scale = float(finite.abs().max()) or 1.0
                normalized = values / scale
                q1, q3 = (finite / scale).quantile([0.25, 0.75])
                spread = q3 - q1
                if spread > 0:
                    outliers = (
                        (normalized < q1 - 1.5 * spread) | (normalized > q3 + 1.5 * spread)
                    ) & ~invalid
                    add(
                        outliers,
                        "Outliers",
                        name,
                        "Outside 1.5 × IQR. A flag, not proof of an error.",
                    )
    add(
        df.duplicated(keep="first"),
        "Duplicate records",
        "All columns",
        "Exact repeat; the first occurrence is retained.",
    )
    profile = []
    for name in df.columns:
        profile.append(
            {
                "Column": name,
                "Detected type": "Numeric candidate" if name in numeric else "Text / identifier",
                "Populated": int((~missing[name]).sum()),
                "Missing": int(missing[name].sum()),
                "Distinct": int(df.loc[~missing[name], name].nunique()),
            }
        )
    issue_frame = pd.DataFrame(issues, columns=["Record", "Issue", "Column", "Value", "Details"])
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "cells": int(df.size),
        "missing": int(missing.sum().sum()),
        "duplicates": int(df.duplicated().sum()),
        "counts": counts,
        "numeric": numeric,
        "issues": issue_frame,
        "profile": pd.DataFrame(profile),
        "complete_pct": float(100 * (~missing).sum().sum() / df.size) if df.size else 0,
        "issue_list_truncated": sum(counts.values()) > len(issue_frame),
    }


def clean(
    df: pd.DataFrame,
    *,
    trim=True,
    deduplicate=True,
    drop_empty=False,
    numeric_fill="Keep missing",
    text_fill=False,
    invalid_numeric=False,
) -> tuple[pd.DataFrame, list[dict]]:
    result = df.copy(deep=True)
    log = []

    def record(action, count):
        log.append({"action": action, "affected": int(count)})

    if trim:
        changed = sum(int(result[c].ne(result[c].str.strip()).sum()) for c in result)
        result = result.apply(lambda c: c.str.strip())
        record("Trim surrounding whitespace", changed)
    nums = numeric_columns(result)
    if invalid_numeric:
        count = 0
        empty = missing_mask(result)
        for name in nums:
            values = pd.to_numeric(result[name], errors="coerce")
            mask = (~empty[name]) & (values.isna() | values.isin([float("inf"), float("-inf")]))
            count += int(mask.sum())
            result.loc[mask, name] = ""
        record("Replace numeric mismatches with empty cells", count)
    if drop_empty:
        mask = missing_mask(result).all(axis=1)
        result = result.loc[~mask].copy()
        record("Remove fully empty records", mask.sum())
    if numeric_fill not in ["Keep missing", "Median"]:
        raise DataError("Choose a supported missing-number strategy.")
    if numeric_fill == "Median":
        count = 0
        empty = missing_mask(result)
        for name in nums:
            mask = empty[name]
            values = pd.to_numeric(result[name], errors="coerce").replace(
                [float("inf"), float("-inf")], float("nan")
            )
            if values.notna().any():
                scale = float(values.abs().max()) or 1.0
                median = float((values / scale).median()) * scale
                result.loc[mask, name] = format(median, ".12g")
                count += int(mask.sum())
        record("Fill missing numeric cells with the column median", count)
    if text_fill:
        count = 0
        empty = missing_mask(result)
        for name in result.columns:
            if name not in nums:
                mask = empty[name]
                result.loc[mask, name] = "Not provided"
                count += int(mask.sum())
        record("Fill missing text cells with Not provided", count)
    # Imputation can create new identical records, so deduplication runs last.
    if deduplicate:
        before = len(result)
        result = result.drop_duplicates(keep="first").copy()
        record(
            "Remove exact repeats after the selected transformations",
            before - len(result),
        )
    if result.empty:
        raise DataError(
            "This plan removes every record. Keep the empty records or change the plan."
        )
    return result.reset_index(drop=True), log


def spreadsheet_safe(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    result = df.copy(deep=True)
    count = 0
    for col in result:

        def protect(value):
            nonlocal count
            text = str(value)
            stripped = text.lstrip()
            dangerous = stripped.startswith(("=", "+", "@", "\t", "\r"))
            if stripped.startswith("-"):
                try:
                    float(stripped)
                except ValueError:
                    dangerous = True
            if dangerous:
                count += 1
                return "'" + text
            return text

        result[col] = result[col].map(protect)
    headers = []
    for name in result.columns:
        safe_name = str(name)
        if safe_name.lstrip().startswith(("=", "+", "-", "@")):
            safe_name = "'" + safe_name
            count += 1
        base = safe_name
        number = 2
        while safe_name in headers:
            safe_name = f"{base} [{number}]"
            number += 1
        headers.append(safe_name)
    result.columns = headers
    return result, count


def report_payload(before: dict, after: dict, log: list[dict], safe_cells=0) -> dict:
    def summary(a):
        return {
            k: a[k]
            for k in [
                "rows",
                "columns",
                "missing",
                "duplicates",
                "counts",
                "complete_pct",
            ]
        }

    return {
        "application": "DataLens",
        "method": "Deterministic checks; no model-based quality score.",
        "before": summary(before),
        "after": summary(after),
        "changes": log,
        "spreadsheet_protected_fields": safe_cells,
        "notes": [
            "Outliers are review flags and are never removed automatically.",
            "Numeric candidates require at least 80% parseable values and three populated cells.",
            "Identifiers are kept as text. Exported data may still need domain-specific review.",
        ],
    }
