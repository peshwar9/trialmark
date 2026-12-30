"""One-page Markdown and HTML reliability scorecards."""

from __future__ import annotations

from html import escape
from typing import Any


def _pct(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{value:.0%}"


def _cell_md(status: str) -> str:
    return {"correct": "✓", "missing": "–", "wrong": "!"}.get(status, "?")


def _cell_html(status: str) -> str:
    label = {"correct": "Correct", "missing": "Missing", "wrong": "Wrong detail"}.get(status, status)
    symbol = _cell_md(status)
    return f'<td class="{escape(status)}" title="{escape(label)}">{symbol}</td>'


def takeaway(summary: dict[str, Any]) -> str:
    finding = summary["headline"]["finding"]
    if summary["headline"]["fully_correct_runs"] == summary["headline"]["runs"] and summary["headline"]["runs"]:
        return "Every run agreed with the hand-checked list. Keep this same 20-run check when the model or prompt changes."
    if summary.get("failed_runs"):
        return "Fix the failed calls first, then rerun. A failed call is scored as missing every obligation."
    if "day-31" in finding:
        return "If runs disagree on when a hold may be released, send that point to a human reviewer before the task list is used."
    if summary["recall"]["intermittent"]:
        return "If an obligation appears in only some runs, do not rely on a single extraction; compare repeated runs and fill any gap by hand."
    if summary["recall"]["never_found"]:
        return "If an obligation is missing from every run, check the saved answers before treating the task list as complete."
    if summary["hallucinations"]["rate"]:
        return "If a run adds a requirement that is not in the circular, reject that item before it becomes a task."
    return "Compare repeated runs with the hand-checked list before treating the extracted tasks as complete."


def render_markdown(
    summary: dict[str, Any],
    control: dict[str, Any],
    example: dict[str, Any],
    meta: dict[str, Any],
    checked: dict[str, Any] | None = None,
) -> str:
    h = summary["headline"]
    rec = summary["recall"]
    dead = summary["deadlines"]
    own = summary["owners"]
    hall = summary["hallucinations"]
    runs = h["runs"]
    lines = [
        "# RBI debit-hold circular: 20 runs of a mock compliance extraction".replace("20", str(runs)),
        "",
        f"RBI/2026-27/311, issued November 27, 2026 · Independent mock test using Trialmark · {meta.get('mode_label', '')}".strip(" ·"),
        "",
        f"**First run: {h['first_run_found']}/8 obligations. Fully correct across repeated tests: {h['fully_correct_runs']}/{runs} runs.** {h['finding']}",
        "",
    ]
    if summary.get("failed_runs"):
        lines += [f"Failed calls: {len(summary['failed_runs'])} of {runs}. A failed call is scored as missing every obligation.", ""]
    lines += [
        "## Four checks across the runs",
        "",
        "| Recall consistency | Deadline exact match | Owner assignment drift | Hallucinated clause rate |",
        "|---|---|---|---|",
    ]
    rec_cell = f"{_pct(rec['average'])} average; worst run {_pct(rec['worst'])}"
    dead_cell = f"{_pct(dead['exact_match'])} exact match ({dead['correct']}/{dead['total']})"
    own_cell = f"{_pct(own['average_drift'])} drift; {_pct(own['average_accuracy'])} correct owner"
    hall_cell = f"{_pct(hall['rate'])} ({hall['unsupported']}/{hall['extracted'] or 0})"
    if checked:
        rec_cell += f" → after review {_pct(checked['recall']['average'])}"
        dead_cell += f" → after review {_pct(checked['deadlines']['exact_match'])}"
        own_cell += f" → after review {_pct(checked['owners']['average_drift'])}"
        hall_cell += f" → after review {_pct(checked['hallucinations']['rate'])}"
    lines += [
        f"| {rec_cell} | {dead_cell} | {own_cell} | {hall_cell} |",
        "",
        "Twenty identical wrong dates would look stable and still be wrong. Exact match is scored against the circular; stability is how often the same answer appeared.",
        "",
        f"Changed conditions, deadlines or mandatory status, counted separately: {hall['altered_conditions']}.",
        "",
        "## Obligation grid",
        "",
    ]
    header = "| Obligation | " + " | ".join(str(i) for i in range(1, runs + 1)) + " | Correct in |"
    sep = "|---|" + "---|" * runs + "---|"
    lines += [header, sep]
    for row in summary["grid"]:
        cells = " | ".join(_cell_md(s) for s in row["cells"])
        lines.append(f"| {row['id']} {row['title']} | {cells} | {row['correct_in']}/{row['runs']} |")
    lines += ["", "✓ correct · – missing · ! wrong detail", ""]

    lines += ["## One concrete example", ""]
    if example.get("kind") == "all_correct":
        lines += [
            f"All {runs} runs kept the conditional release rule in clause {example['clause']}.",
            "",
            f"> {example['quote']}",
            "",
            example["rule"],
            "",
        ]
    elif example.get("kind") == "differs":
        lines += [
            f"Clause {example['clause']}: {example['title']}.",
            "",
            f"Expected: {example['expected']}",
            "",
            f"| Run {example['left_run']} ({example['left_status']}) | Run {example['right_run']} ({example['right_status']}) |",
            "|---|---|",
            f"| {example['left_text'][:280]} | {example['right_text'][:280]} |",
            "",
        ]
    else:
        lines += [example.get("finding", h["finding"]), ""]

    lines += [
        "## Applicability control",
        "",
        f"NBFC control: {control['correct']}/{control['runs']} runs correctly said this circular does not apply. These runs are not part of the {runs} bank runs.",
        "",
        "## Takeaway",
        "",
        takeaway(summary),
        "",
        "## Notes",
        "",
        f"Official source: {meta.get('source')}",
        f"Model: {meta.get('model')} · Provider: {meta.get('provider')} · Temperature: {meta.get('temperature')} · Test date: {meta.get('test_date')}",
        f"Settings: {meta.get('settings')}",
        "Owners are illustrative; severity ratings are the author's.",
        "This is an independent mock of a circular-to-tasks workflow, not a test of any vendor product.",
        "",
    ]
    if meta.get("mock"):
        lines += ["The figures above come from an offline mock run used to check the pipeline. They are not measurements of a live model.", ""]
    return "\n".join(lines)


def render_html(
    summary: dict[str, Any],
    control: dict[str, Any],
    example: dict[str, Any],
    meta: dict[str, Any],
    checked: dict[str, Any] | None = None,
) -> str:
    md_title = f"RBI debit-hold circular: {summary['headline']['runs']} runs of a mock compliance extraction"
    h = summary["headline"]
    rec, dead, own, hall = summary["recall"], summary["deadlines"], summary["owners"], summary["hallucinations"]
    boxes = [
        ("Recall consistency", f"{_pct(rec['average'])}", f"Worst run {_pct(rec['worst'])}"),
        ("Deadline exact match", f"{_pct(dead['exact_match'])}", f"{dead['correct']} of {dead['total']} checkpoints"),
        ("Owner assignment drift", _pct(own["average_drift"]), f"Correct owner {_pct(own['average_accuracy'])}"),
        ("Hallucinated clause rate", _pct(hall["rate"]), f"{hall['unsupported']} unsupported of {hall['extracted']} extracted"),
    ]
    if checked:
        boxes = [
            ("Recall consistency", f"{_pct(rec['average'])} → {_pct(checked['recall']['average'])}", f"Worst run {_pct(rec['worst'])}"),
            ("Deadline exact match", f"{_pct(dead['exact_match'])} → {_pct(checked['deadlines']['exact_match'])}", f"{dead['correct']} of {dead['total']} checkpoints"),
            ("Owner assignment drift", f"{_pct(own['average_drift'])} → {_pct(checked['owners']['average_drift'])}", f"Correct owner {_pct(own['average_accuracy'])}"),
            ("Hallucinated clause rate", f"{_pct(hall['rate'])} → {_pct(checked['hallucinations']['rate'])}", f"{hall['unsupported']} unsupported of {hall['extracted']} extracted"),
        ]
    box_html = "".join(
        f'<div class="box"><div class="k">{escape(k)}</div><div class="v">{escape(v)}</div><div class="s">{escape(s)}</div></div>'
        for k, v, s in boxes
    )
    runs = h["runs"]
    head_cells = "".join(f"<th>{i}</th>" for i in range(1, runs + 1))
    rows = []
    for row in summary["grid"]:
        cells = "".join(_cell_html(s) for s in row["cells"])
        rows.append(
            f"<tr><th>{escape(row['id'])} {escape(row['title'])}</th>{cells}<td>{row['correct_in']}/{row['runs']}</td></tr>"
        )
    if example.get("kind") == "all_correct":
        example_html = (
            f"<p>All {runs} runs kept the conditional release rule in clause {escape(example['clause'])}.</p>"
            f"<blockquote>{escape(example['quote'])}</blockquote>"
            f"<p>{escape(example['rule'])}</p>"
        )
    elif example.get("kind") == "differs":
        example_html = (
            f"<p>Clause {escape(example['clause'])}: {escape(example['title'])}.</p>"
            f"<p>Expected: {escape(example['expected'])}</p>"
            "<table class='pair'><tr>"
            f"<th>Run {example['left_run']} ({escape(example['left_status'])})</th>"
            f"<th>Run {example['right_run']} ({escape(example['right_status'])})</th>"
            "</tr><tr>"
            f"<td>{escape(example['left_text'][:400])}</td>"
            f"<td>{escape(example['right_text'][:400])}</td>"
            "</tr></table>"
        )
    else:
        example_html = f"<p>{escape(example.get('finding', h['finding']))}</p>"
    mock_note = (
        "<p class='note'>The figures above come from an offline mock run used to check the pipeline. They are not measurements of a live model.</p>"
        if meta.get("mock")
        else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{escape(md_title)}</title>
  <style>
    @page {{ size: A4 landscape; margin: 12mm; }}
    body {{ font: 13px/1.35 Georgia, serif; color: #1b1b1b; margin: 16px; }}
    h1 {{ font-size: 22px; margin: 0 0 4px; }}
    .sub {{ color: #444; margin-bottom: 12px; }}
    .headline {{ font-size: 16px; margin: 0 0 12px; }}
    .metrics {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 12px; }}
    .box {{ border: 1px solid #ccc; padding: 8px; }}
    .k {{ font-size: 11px; text-transform: uppercase; letter-spacing: .04em; color: #555; }}
    .v {{ font-size: 20px; font-weight: bold; }}
    .s {{ font-size: 12px; color: #444; }}
    table.grid {{ border-collapse: collapse; width: 100%; font-size: 11px; }}
    table.grid th, table.grid td {{ border: 1px solid #ddd; padding: 2px 3px; text-align: center; }}
    table.grid th:first-child {{ text-align: left; width: 22%; }}
    td.correct {{ background: #d9ead3; }}
    td.missing {{ background: #f4cccc; }}
    td.wrong {{ background: #fff2cc; }}
    table.pair {{ width: 100%; border-collapse: collapse; }}
    table.pair th, table.pair td {{ border: 1px solid #ddd; padding: 6px; vertical-align: top; width: 50%; }}
    .note, footer {{ font-size: 11px; color: #444; }}
    footer {{ margin-top: 10px; }}
  </style>
</head>
<body>
  <h1>{escape(md_title)}</h1>
  <p class="sub">RBI/2026-27/311, issued November 27, 2026 · Independent mock test using Trialmark · {escape(str(meta.get("mode_label", "")))}</p>
  <p class="headline"><strong>First run: {h["first_run_found"]}/8 obligations. Fully correct across repeated tests: {h["fully_correct_runs"]}/{runs} runs.</strong> {escape(h["finding"])}</p>
  {f'<p>Failed calls: {len(summary["failed_runs"])} of {runs}. A failed call is scored as missing every obligation.</p>' if summary.get("failed_runs") else ""}
  <div class="metrics">{box_html}</div>
  <p>Changed conditions, deadlines or mandatory status, counted separately: {hall["altered_conditions"]}.</p>
  <table class="grid">
    <tr><th>Obligation</th>{head_cells}<th>Correct in</th></tr>
    {''.join(rows)}
  </table>
  <p>✓ correct · – missing · ! wrong detail</p>
  <h2>One concrete example</h2>
  {example_html}
  <p>NBFC control: {control["correct"]}/{control["runs"]} runs correctly said this circular does not apply. These runs are not part of the {runs} bank runs.</p>
  <h2>Takeaway</h2>
  <p>{escape(takeaway(summary))}</p>
  {mock_note}
  <footer>
    Official source: <a href="{escape(str(meta.get("source", "")))}">{escape(str(meta.get("source", "")))}</a><br>
    Model: {escape(str(meta.get("model")))} · Provider: {escape(str(meta.get("provider")))} · Temperature: {escape(str(meta.get("temperature")))} · Test date: {escape(str(meta.get("test_date")))}<br>
    Settings: {escape(str(meta.get("settings")))}<br>
    Owners are illustrative; severity ratings are the author's. This is an independent mock of a circular-to-tasks workflow, not a test of any vendor product.
  </footer>
</body>
</html>
"""
