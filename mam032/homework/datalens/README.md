---
title: DataLens
emoji: 🔎
colorFrom: purple
colorTo: gray
sdk: gradio
sdk_version: 6.33.0
python_version: '3.12'
app_file: app.py
pinned: false
---

# DataLens — CSV quality workspace

DataLens is a small Gradio application for Professional Training Homework 4. Upload a CSV, audit its quality, preview selected transformations and download the reviewed dataset and JSON report.

## Live application

[Open DataLens on Hugging Face Spaces](https://huggingface.co/spaces/mimynu/datalens). The app is deployed on the free ZeroGPU tier. Its core audit/cleaning operations run on CPU; the optional numeric-summary action uses shared GPU time. An idle free Space may take time to wake up.

## Features

- UTF-8 CSV parsing with comma, semicolon, tab and pipe delimiter detection.
- Checks for empty cells, exact duplicate records, numeric mismatches, 1.5×IQR outlier flags and surrounding whitespace.
- Column profiles, missingness chart and a filterable issue browser.
- Readable Inter typography (16px body, 14px controls), keyboard focus, reduced-motion support and responsive layouts down to 320px.
- Explicit cleaning rules and before/after previews. Original records are kept separately.
- Per-session state and separate export files. A new dataset or changed plan invalidates old exports.
- Spreadsheet-safe exports protect formula-like values and headers by default.
- A built-in **synthetic** sales example with deliberately inserted issues.
- A responsive dark workspace with locally bundled Inter typography and reduced-motion support.

## Run locally

From this folder, with Python 3.12:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:7864/`. For Windows, activate `.venv\Scripts\activate` instead. `PORT` and `DATALENS_HOST` can override the local bind settings.

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The tests cover malformed inputs, literal NA values, delimiters, identifier preservation, numeric heuristics, non-destructive cleaning, bounded issue lists, formula-safe export and isolated sessions.

## How to use

1. Click **Try sample dataset**, or upload a UTF-8 CSV.
2. Review the summary and column profile in **Overview**.
3. Inspect original records and filtered flags in **Data explorer**.
4. Choose rules in **Cleaning plan**, then click **Preview changes**.
5. Open **Export** and download the CSV and JSON audit report.

Default cleaning trims values and removes exact repeats after all selected transformations, including filling missing values. Filling missing values or replacing numeric mismatches requires explicit selection. Outlier flags are never used to remove records automatically. Dataset changes, previews and plan invalidation are queued in order to prevent stale exports during overlapping requests; this small demo serializes those actions across visitors.

## Limits and interpretation

- Up to 8 MB, 25,000 records and 100 columns per file.
- The data preview shows at most 150 records. The issue browser shows a bounded sample of up to 2,000 flags, with up to 500 per check/column; summary counts cover the full dataset.
- The missingness chart shows the 12 columns with the most missing cells. The profile includes every column; full names remain in chart tooltips and the profile.
- Whitespace-only cells are missing. Strings such as `NA` and `NULL` remain literal values.
- A numeric candidate needs at least three populated cells and at least 80% parseable numeric values. Common identifier/phone/postal columns are excluded. These are heuristics, not authoritative schema inference.
- IQR flags identify unusual values, not proven errors. Domain-specific validity is outside the app's scope.
- There is no ML quality score, external model API or automatic claim that the exported dataset is error-free.
- Files are processed on the server. Use non-sensitive or synthetic data in a public demo. Session state and application-owned export directories expire after approximately one hour; Gradio cache cleanup runs periodically.

## Hugging Face Spaces

Create a Gradio Space and copy this folder's application files to the Space repository root. The YAML above supplies the SDK and entrypoint. On Spaces the app listens on `0.0.0.0:7860`; locally it uses `127.0.0.1:7864`.

Check account eligibility and the current hosting requirements in the [official Spaces guide](https://huggingface.co/docs/hub/spaces-overview) before choosing hardware. The deployment linked above has been tested through its public browser interface.

Following the instructor’s clarification, the course submission uses `homework4.txt` with the actual Space URL, rather than a localhost or temporary share link.

## Optional numeric summary

The Data explorer includes a numeric-summary action. On ZeroGPU it transfers the selected finite numeric values to CUDA and computes the range, mean and quartiles with PyTorch. The output identifies the actual GPU backend. Local runs use a pandas CPU fallback. This is an optional descriptive-statistics tool, not an ML model. The main CSV audit and cleaning operations stay on CPU.

## Source map

- `app.py`: Gradio screens, session callbacks, charts and downloads.
- `engine.py`: CSV validation, audit rules, cleaning and export protection.
- `gpu_summary.py`: optional GPU numeric statistics and local CPU fallback.
- `assets/workspace.css`: responsive layout and interaction styling.
- `examples/sales_sample.csv`: deterministic synthetic demonstration records.
- `tests/`: regression tests for data and export workflows.

## Design and assets

The interface uses an original DataLens wordmark and implementation. Visual direction references the [Linear interface design](https://linear.app/now/behind-the-latest-design-refresh), [Hex workspace](https://learn.hex.tech/docs/getting-started/develop-your-notebook), [Metabase dashboards](https://www.metabase.com/product/interactive-dashboards) and [Cleanlab issue-review workflow](https://help.cleanlab.ai/studio/quickstart/web/). It does not reproduce their services or proprietary capabilities.

Inter is bundled under the SIL Open Font License in `assets/Inter-OFL.txt`. No external font request is required.
