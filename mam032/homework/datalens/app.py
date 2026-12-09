"""DataLens: a Gradio CSV audit and cleaning workspace."""

from __future__ import annotations

import html
import json
import os
import shutil
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import quote

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
import gradio as gr
import pandas as pd
import plotly.graph_objects as go

from engine import (
    ISSUE_TYPES,
    DataError,
    audit,
    clean,
    read_csv,
    report_payload,
    spreadsheet_safe,
)
from gpu_summary import run_numeric_summary

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "examples/sales_sample.csv"
FONT = quote(str(ROOT / "assets/Inter.woff2"), safe="/")
CSS = (
    (ROOT / "assets/workspace.css").read_text().replace("__FONT_URL__", f"/gradio_api/file={FONT}")
)
EXPORT_ROOT = Path(tempfile.gettempdir()) / "datalens-workspace-exports"


def expire_exports():
    # Only application-owned export directories are eligible for removal.
    while True:
        if EXPORT_ROOT.exists():
            for folder in EXPORT_ROOT.iterdir():
                try:
                    if (
                        folder.is_dir()
                        and not folder.is_symlink()
                        and time.time() - folder.stat().st_mtime > 3600
                    ):
                        shutil.rmtree(folder)
                except OSError:
                    pass
        time.sleep(300)


COLORS = {
    "Missing values": "#a59bff",
    "Duplicate records": "#79c7bb",
    "Numeric mismatches": "#ebba77",
    "Outliers": "#e797a8",
    "Extra whitespace": "#8db1df",
}


def esc(value):
    return html.escape(str(value))


def stats_html(a=None):
    values = [
        (f"{a['rows']:,}" if a else "—", "Records", "Rows in your dataset"),
        (str(a["columns"]) if a else "—", "Columns", "Fields to explore"),
        (str(a["missing"]) if a else "—", "Missing cells", "Blank or whitespace only"),
        (
            str(a["duplicates"]) if a else "—",
            "Exact repeats",
            "Extra copies of a record",
        ),
    ]
    return (
        '<div class="metric-grid">'
        + "".join(
            f'<div class="metric"><span>{label}</span><strong>{value}</strong><small>{note}</small></div>'
            for value, label, note in values
        )
        + "</div>"
    )


def header_html(name=None, a=None):
    if not a:
        return '<div class="page-heading"><div class="eyebrow">YOUR DATA, IN FOCUS</div><h1>A clearer view of your data.</h1><p>Find the gaps. Review the changes. Export with confidence.</p></div>'
    return f'<div class="page-heading"><div class="eyebrow">DATASET OVERVIEW <span class="live-dot"></span> ANALYZED</div><h1>{esc(name)}</h1><p>{a["rows"]:,} records <span>·</span> {a["columns"]} columns <span>·</span> Original values preserved</p></div>'


def status_html(a=None):
    if not a:
        return '<div class="audit-status"><span class="status-orb"></span><div><strong>Ready when you are</strong><p>Upload a CSV or start with the sample dataset.</p></div></div>'
    flags = sum(a["counts"].values())
    return f'<div class="audit-status"><span class="status-orb done"></span><div><strong>Audit complete <span class="mini-badge">{flags:,} flags</span></strong><p>{a["complete_pct"]:.1f}% of cells populated. Flags can overlap; outliers are suggestions for review.</p></div></div>'


def issue_cards(a=None):
    return (
        '<div class="issue-list">'
        + "".join(
            f'<div class="issue-item"><span class="issue-dot" style="background:{COLORS[k]}"></span><span>{k}</span><strong>{a["counts"][k] if a else "—"}</strong></div>'
            for k in ISSUE_TYPES
        )
        + "</div>"
    )


def plot_missing(a=None):
    fig = go.Figure()
    if a and a["missing"]:
        p = a["profile"].loc[lambda frame: frame.Missing.gt(0)]
        p = p.sort_values("Missing", ascending=False, kind="stable").head(12).iloc[::-1]
        fig.add_bar(
            x=p["Missing"],
            y=p["Column"].map(esc),
            orientation="h",
            marker_color="#9585ef",
            marker_cornerradius=4,
            hovertemplate="%{y}: %{x} missing cells<extra></extra>",
        )
    else:
        fig.add_annotation(
            text="No missing cells detected" if a else "Your column audit will appear here",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
            font={"color": "#b6b7c6", "size": 14},
        )
    fig.update_layout(
        height=max(270, len(p) * 28 + 50) if a and a["missing"] else 270,
        margin={"l": 10, "r": 25, "t": 12, "b": 32},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, Arial", "color": "#b6b7c6", "size": 14},
        hoverlabel={"font": {"family": "Inter, Arial", "size": 14}},
        xaxis={
            "gridcolor": "#2a2b33",
            "zeroline": False,
            "title": None,
            "visible": bool(a and a["missing"]),
            "automargin": True,
            "dtick": 1 if a and a["missing"] < 10 else None,
        },
        yaxis={
            "gridcolor": "rgba(0,0,0,0)",
            "visible": bool(a and a["missing"]),
            "automargin": True,
            "ticklabelstandoff": 8,
        },
        showlegend=False,
        transition={"duration": 180},
    )
    if a and a["missing"]:
        fig.update_yaxes(
            tickvals=p["Column"].map(esc).tolist(),
            ticktext=[
                esc(str(name)[:21] + "…" if len(str(name)) > 22 else name) for name in p["Column"]
            ],
        )
    return fig


def frame_preview(df):
    # A read-only display; raw data remains separate from any cleaned/exported frame.
    view = df.head(150).copy()
    return view


def download_update(path=None):
    return gr.update(value=str(path) if path else None, interactive=bool(path))


def load_dataset(path):
    if not path:
        raise gr.Error("Choose a CSV file first, or try the sample dataset.")
    try:
        df = read_csv(path)
        a = audit(df)
    except (DataError, OSError) as exc:
        raise gr.Error(
            f"This file was not loaded. The previous dataset, if any, is unchanged. {exc}"
        ) from exc
    name = Path(path).name
    state = {"original": df, "audit": a, "name": name, "cleaned": None, "log": []}
    notice = f"Showing the first {min(150, len(df))} of {len(df):,} records. Original strings and identifiers are preserved."
    return (
        state,
        header_html(name, a),
        stats_html(a),
        status_html(a),
        issue_cards(a),
        plot_missing(a),
        a["profile"],
        frame_preview(df),
        a["issues"],
        notice,
        gr.update(interactive=True),
        download_update(),
        download_update(),
        '<div class="preview-empty">Your cleaning preview will appear here.<br><small>Choose a plan, then select Preview changes.</small></div>',
        pd.DataFrame(),
        pd.DataFrame(),
        gr.update(selected="overview"),
        f'<div class="source-file"><span class="file-symbol">▤</span><div><strong>{esc(name)}</strong><small>{len(df):,} records · UTF-8 CSV</small></div><span class="file-check">✓</span></div>',
        gr.update(value="All issues"),
        gr.update(choices=a["numeric"], value=a["numeric"][0] if a["numeric"] else None),
        pd.DataFrame(),
        gr.update(interactive=bool(a["numeric"])),
    )


def reset_workspace():
    return (
        None,
        header_html(),
        stats_html(),
        status_html(),
        issue_cards(),
        plot_missing(),
        pd.DataFrame(columns=["Column", "Detected type", "Populated", "Missing", "Distinct"]),
        pd.DataFrame(),
        pd.DataFrame(columns=["Record", "Issue", "Column", "Value", "Details"]),
        "Upload a CSV or try the sample dataset to explore its records.",
        gr.update(interactive=False),
        download_update(),
        download_update(),
        '<div class="preview-empty">Your cleaning preview will appear here.<br><small>Choose a plan after loading a dataset.</small></div>',
        pd.DataFrame(),
        pd.DataFrame(),
        gr.update(selected="overview"),
        '<div class="source-empty">No dataset connected yet</div>',
        gr.update(value="All issues"),
        gr.update(choices=[], value=None),
        pd.DataFrame(),
        gr.update(interactive=False),
    )


def load_example():
    return load_dataset(SAMPLE)


def filter_issues(state, category):
    if not state:
        return pd.DataFrame()
    issues = state["audit"]["issues"]
    return issues if category == "All issues" else issues.loc[issues["Issue"].eq(category)]


def apply_plan(
    state,
    trim,
    deduplicate,
    drop_empty,
    numeric_fill,
    text_fill,
    invalid_numeric,
    safe_export,
):
    if not state:
        raise gr.Error("Upload a CSV or load the sample before cleaning.")
    try:
        result, log = clean(
            state["original"],
            trim=trim,
            deduplicate=deduplicate,
            drop_empty=drop_empty,
            numeric_fill=numeric_fill,
            text_fill=text_fill,
            invalid_numeric=invalid_numeric,
        )
    except DataError as exc:
        raise gr.Error(str(exc)) from exc
    after = audit(result)
    exported, count = spreadsheet_safe(result) if safe_export else (result.copy(), 0)
    EXPORT_ROOT.mkdir(mode=0o700, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="session-", dir=EXPORT_ROOT))
    csv_path, json_path = (
        folder / "datalens_cleaned.csv",
        folder / "datalens_audit.json",
    )
    exported.to_csv(csv_path, index=False, encoding="utf-8-sig")
    payload = report_payload(state["audit"], after, log, count)
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    next_state = dict(state, cleaned=result, log=log)
    changes = pd.DataFrame(log, columns=["action", "affected"]).rename(
        columns={"action": "Change", "affected": "Affected cells / records"}
    )
    before = state["audit"]
    summary = (
        f'<div class="comparison-summary"><span class="success-label">✓ PREVIEW READY</span>'
        f"<h3>Your data, with a little less noise.</h3><p>{before['rows']:,} → {after['rows']:,} records "
        f"<span>·</span> {before['missing']} → {after['missing']} missing cells "
        f"<span>·</span> {before['duplicates']} → {after['duplicates']} exact repeats</p>"
        f"<small>Original retained. Outliers stay in the data. Spreadsheet protection: {count} CSV fields prefixed in the export.</small></div>"
    )
    return (
        next_state,
        summary,
        frame_preview(result),
        changes,
        download_update(csv_path),
        download_update(json_path),
        gr.update(selected="cleaning"),
    )


LOGO = '<div class="brand"><span class="brand-icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 18V11M11 18V6M17 18V3" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><circle cx="18" cy="17" r="4" stroke="currentColor" stroke-width="1.5"/></svg></span><strong>DataLens</strong></div>'


def markup(value):
    """Use the workspace styles for custom markup."""
    return gr.HTML(value, apply_default_css=False)


def build_app():
    with gr.Blocks(
        title="DataLens · Data quality workspace",
        analytics_enabled=False,
        fill_width=True,
        delete_cache=(3600, 3600),
    ) as demo:
        state = gr.State(None, time_to_live=3600)
        with gr.Row(elem_id="app-shell", equal_height=False):
            with gr.Column(scale=0, min_width=220, elem_id="sidebar"):
                markup(LOGO)
                markup(
                    '<div class="workspace-tag"><span class="workspace-avatar">D</span> Personal workspace <span>CSV</span></div>'
                )
                markup('<div class="nav-label">WORKSPACE</div>')
                overview_nav = gr.Button(
                    "Overview",
                    variant="primary",
                    elem_classes=["nav-button"],
                    icon=str(ROOT / "assets/icons/overview.svg"),
                )
                data_nav = gr.Button(
                    "Data explorer",
                    elem_classes=["nav-button"],
                    icon=str(ROOT / "assets/icons/data.svg"),
                )
                clean_nav = gr.Button(
                    "Cleaning plan",
                    elem_classes=["nav-button"],
                    icon=str(ROOT / "assets/icons/clean.svg"),
                )
                export_nav = gr.Button(
                    "Export dataset",
                    elem_classes=["nav-button"],
                    icon=str(ROOT / "assets/icons/export.svg"),
                )
                markup('<div class="nav-label import-label">YOUR DATASET</div>')
                source_info = markup('<div class="source-empty">No dataset connected yet</div>')
                upload = gr.File(
                    label="Import CSV",
                    file_types=[".csv"],
                    type="filepath",
                    elem_id="csv-upload",
                    height=130,
                )
                markup(
                    '<div class="upload-help">UTF-8 · Up to 8 MB<br>25,000 records / 100 columns</div>'
                )
                markup(
                    '<div class="sidebar-bottom"><div class="sidebar-note"><span class="tiny-orb"></span> A little clarity goes a long way.<p>Review every change.<br>Keep your original.</p></div><div class="account"><span class="account-avatar">M</span><div>Student workspace<small>Professional Training · HW4</small></div></div></div>'
                )
            with gr.Column(scale=1, min_width=300, elem_id="main-workspace"):
                markup(
                    '<div class="topline"><div><span class="crumb-icon">◫</span> Workspace <span class="crumb-slash">/</span> Data quality</div></div>'
                )
                with gr.Row(elem_id="heading-row"):
                    with gr.Column(scale=5, min_width=280):
                        heading = markup(header_html())
                    with gr.Column(scale=1, min_width=165, elem_id="sample-column"):
                        sample = gr.Button(
                            "Try sample dataset",
                            variant="primary",
                            elem_id="sample-button",
                        )
                metrics = markup(stats_html())
                with gr.Tabs(
                    selected="overview",
                    elem_id="workspace-tabs",
                    overflow_behavior="wrap",
                ) as tabs:
                    with gr.Tab("Overview", id="overview") as overview_tab:
                        status = markup(status_html())
                        with gr.Row(equal_height=True, elem_id="insight-row"):
                            with gr.Column(scale=3, min_width=300, elem_classes=["dl-panel"]):
                                markup(
                                    '<div class="panel-title"><h2>Missing cells by column</h2><span>TOP 12</span></div>'
                                )
                                missing_plot = gr.Plot(
                                    plot_missing(),
                                    show_label=False,
                                    container=False,
                                    elem_id="missing-chart",
                                )
                                markup(
                                    '<p class="chart-note">Columns with missing cells, highest first. Review every column in the profile below.</p>'
                                )
                            with gr.Column(scale=2, min_width=260, elem_classes=["dl-panel"]):
                                markup(
                                    '<div class="panel-title"><h2>What needs attention</h2><span>5 CHECKS</span></div>'
                                )
                                issues_summary = markup(issue_cards())
                        with gr.Column(min_width=0, elem_classes=["dl-panel", "schema-panel"]):
                            markup(
                                '<div class="panel-title"><h2>Column profile</h2><span>SCHEMA EXPLORER</span></div>'
                            )
                            profile = gr.Dataframe(
                                headers=[
                                    "Column",
                                    "Detected type",
                                    "Populated",
                                    "Missing",
                                    "Distinct",
                                ],
                                interactive=False,
                                show_label=False,
                                max_height=300,
                                wrap=False,
                                column_widths=[160, 170, 95, 95, 95],
                            )
                        markup(
                            '<p class="footnote">Rule-based checks. Numeric candidates and outlier flags are starting points for review.</p>'
                        )
                    with gr.Tab("Data explorer", id="explorer") as explorer_tab:
                        markup(
                            '<div class="section-heading"><h2>A closer look at your records.</h2><p>Explore the input and review each flagged value before choosing a cleaning plan.</p></div>'
                        )
                        preview_note = gr.Markdown(
                            "Upload a CSV or try the sample dataset to explore its records.",
                            elem_classes=["muted-note"],
                        )
                        data_table = gr.Dataframe(
                            value=pd.DataFrame(),
                            headers=[],
                            column_count=(0, "dynamic"),
                            interactive=False,
                            label="Original dataset",
                            max_height=450,
                            wrap=False,
                            show_search="search",
                            show_row_numbers=True,
                        )
                        markup(
                            '<div class="section-heading small"><h2>Issue browser</h2><p>Record numbers start at 1, excluding the header. Up to 2,000 flags are shown; summary counts cover the full dataset.</p></div>'
                        )
                        issue_filter = gr.Dropdown(
                            ["All issues"] + ISSUE_TYPES,
                            value="All issues",
                            label="Filter issues",
                            min_width=200,
                        )
                        issue_table = gr.Dataframe(
                            headers=["Record", "Issue", "Column", "Value", "Details"],
                            interactive=False,
                            label="Flagged values",
                            max_height=380,
                            wrap=True,
                            show_search="search",
                        )
                        markup(
                            '<div class="section-heading small"><h2>Numeric summary</h2><p>Optional statistics on the original dataset, using a shared GPU when hosted on ZeroGPU; a CPU fallback runs locally. The main audit and cleaning flow does not request GPU time.</p></div>'
                        )
                        numeric_column = gr.Dropdown(
                            choices=[], label="Numeric column", interactive=True
                        )
                        gpu_button = gr.Button(
                            "Compute numeric summary", variant="secondary", interactive=False
                        )
                        gpu_result = gr.Dataframe(
                            headers=["Statistic", "Value", "Backend"],
                            interactive=False,
                            label="Numeric statistics",
                            wrap=False,
                        )
                    with gr.Tab("Cleaning plan", id="cleaning") as cleaning_tab:
                        markup(
                            '<div class="section-heading"><h2>Make changes with intention.</h2><p>Choose the transformations you need. Preview the result, then export it.</p></div>'
                        )
                        with gr.Row(equal_height=False):
                            with gr.Column(
                                scale=2,
                                min_width=280,
                                elem_classes=["dl-panel", "plan-panel"],
                            ):
                                gr.Markdown("### Cleaning rules")
                                trim = gr.Checkbox(True, label="Trim surrounding whitespace")
                                deduplicate = gr.Checkbox(
                                    True, label="Remove exact duplicate records"
                                )
                                drop_empty = gr.Checkbox(False, label="Remove fully empty records")
                                invalid = gr.Checkbox(
                                    False,
                                    label="Replace numeric mismatches with missing",
                                )
                                fill = gr.Dropdown(
                                    ["Keep missing", "Median"],
                                    value="Keep missing",
                                    label="Missing numeric values",
                                )
                                text_fill = gr.Checkbox(
                                    False, label="Fill missing text with “Not provided”"
                                )
                                safe = gr.Checkbox(
                                    True,
                                    label="Spreadsheet-safe export",
                                    info="Prefix formula-like values and headers in the CSV. Negative numbers stay numeric.",
                                )
                                apply = gr.Button(
                                    "Preview changes",
                                    variant="primary",
                                    interactive=False,
                                )
                            with gr.Column(scale=3, min_width=300, elem_classes=["dl-panel"]):
                                summary = markup(
                                    '<div class="preview-empty">Your cleaning preview will appear here.<br><small>Your original dataset stays unchanged.</small></div>'
                                )
                                change_log = gr.Dataframe(
                                    headers=["Change", "Affected cells / records"],
                                    interactive=False,
                                    show_label=False,
                                    wrap=True,
                                )
                        cleaned_table = gr.Dataframe(
                            value=pd.DataFrame(),
                            headers=[],
                            column_count=(0, "dynamic"),
                            interactive=False,
                            label="Cleaned dataset preview",
                            max_height=350,
                            show_row_numbers=True,
                        )
                    with gr.Tab("Export", id="export") as export_tab:
                        markup(
                            '<div class="section-heading"><h2>Good data, ready for what’s next.</h2><p>First create a preview in Cleaning plan. Then download the CSV and its transparent change report.</p></div>'
                        )
                        with gr.Row():
                            with gr.Column(elem_classes=["dl-panel"]):
                                gr.Markdown(
                                    "### Cleaned dataset\nCSV with the transformations you selected. Your original file is not overwritten."
                                )
                                csv_download = gr.DownloadButton(
                                    "Download cleaned CSV",
                                    interactive=False,
                                    elem_id="download-csv",
                                )
                            with gr.Column(elem_classes=["dl-panel"]):
                                gr.Markdown(
                                    "### Audit & change report\nJSON with before/after counts, transformations and limitations."
                                )
                                report_download = gr.DownloadButton(
                                    "Download audit report",
                                    interactive=False,
                                    elem_id="download-report",
                                )
                        markup(
                            '<p class="footnote">Files are processed on the app server. Use sample or non-sensitive data on a public demo. Uploaded and generated files expire from the Gradio cache periodically.</p>'
                        )
                markup(
                    '<div class="workspace-footer"><span><span class="tiny-orb"></span> DataLens <span class="footer-muted">/ A clearer starting point.</span></span><span>Built with Python & Gradio</span></div>'
                )
        load_outputs = [
            state,
            heading,
            metrics,
            status,
            issues_summary,
            missing_plot,
            profile,
            data_table,
            issue_table,
            preview_note,
            apply,
            csv_download,
            report_download,
            summary,
            cleaned_table,
            change_log,
            tabs,
            source_info,
            issue_filter,
            numeric_column,
            gpu_result,
            gpu_button,
        ]
        # Keep dataset loads, previews and invalidation in order, including rapid clicks.
        data_queue = {"concurrency_id": "workspace-data", "concurrency_limit": 1}
        upload.upload(load_dataset, upload, load_outputs, api_name="audit_csv", **data_queue)
        upload.clear(reset_workspace, None, load_outputs, api_name=False, **data_queue)
        sample.click(load_example, None, load_outputs, api_name="sample_dataset", **data_queue)
        issue_filter.change(filter_issues, [state, issue_filter], issue_table, api_name=False)
        apply.click(
            apply_plan,
            [state, trim, deduplicate, drop_empty, fill, text_fill, invalid, safe],
            [
                state,
                summary,
                cleaned_table,
                change_log,
                csv_download,
                report_download,
                tabs,
            ],
            api_name="preview_cleaning",
            **data_queue,
        )

        gpu_button.click(
            run_numeric_summary,
            [state, numeric_column],
            gpu_result,
            api_name="numeric_summary",
            **data_queue,
        )
        nav_buttons = [overview_nav, data_nav, clean_nav, export_nav]
        tab_names = ["overview", "explorer", "cleaning", "export"]

        def navigation_updates(selected):
            return [
                gr.update(variant="primary" if name == selected else "secondary")
                for name in tab_names
            ]

        for button, tab_id, tab in zip(
            nav_buttons,
            tab_names,
            [overview_tab, explorer_tab, cleaning_tab, export_tab],
        ):
            button.click(
                lambda selected=tab_id: [
                    gr.update(selected=selected),
                    *navigation_updates(selected),
                ],
                outputs=[tabs, *nav_buttons],
                api_name=False,
            )
            tab.select(
                lambda selected=tab_id: navigation_updates(selected),
                outputs=nav_buttons,
                api_name=False,
            )

        def invalidate_preview(current):
            if current:
                current = dict(current, cleaned=None, log=[])
            return (
                current,
                '<div class="preview-empty">Plan updated.<br><small>Select Preview changes to prepare a new export.</small></div>',
                pd.DataFrame(),
                pd.DataFrame(),
                download_update(),
                download_update(),
            )

        for control in [trim, deduplicate, drop_empty, fill, text_fill, invalid, safe]:
            control.change(
                invalidate_preview,
                state,
                [
                    state,
                    summary,
                    cleaned_table,
                    change_log,
                    csv_download,
                    report_download,
                ],
                api_name=False,
                **data_queue,
            )
    return demo


def launch():
    global demo
    demo = build_app()
    threading.Thread(target=expire_exports, daemon=True).start()
    theme = gr.themes.Base(
        primary_hue="violet", neutral_hue="slate", font=["Inter", "Arial", "sans-serif"]
    )
    demo.queue(default_concurrency_limit=4, max_size=16).launch(
        server_name=os.environ.get(
            "DATALENS_HOST", "0.0.0.0" if os.environ.get("SPACE_ID") else "127.0.0.1"
        ),
        server_port=int(os.environ.get("PORT", "7860" if os.environ.get("SPACE_ID") else "7864")),
        theme=theme,
        css=CSS,
        head='<meta name="color-scheme" content="dark"><style>html,body,gradio-app{background:#17181c!important;padding:0!important;margin:0!important}</style>',
        allowed_paths=[str(ROOT / "assets")],
        max_file_size="8mb",
        footer_links=[],
        inbrowser=False,
        show_error=False,
    )


if __name__ == "__main__":
    launch()
