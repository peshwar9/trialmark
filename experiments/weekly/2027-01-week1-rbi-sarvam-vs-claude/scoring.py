"""Score saved weekly runs: pass criteria, exact facts, clusters, contradictions.

Scoring reads the frozen questions.json. It does not call a model. Semantic
clustering is deterministic and explained in cluster_answers().
"""

from __future__ import annotations

import json
import re
import string
import struct
import zlib
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
QUESTIONS_PATH = HERE / "questions.json"

_SPACE = re.compile(r"\s+")
_PUNCT = str.maketrans("", "", string.punctuation.replace("-", ""))
NOT_STATED_MARKERS = (
    "not stated",
    "not specified",
    "not mentioned",
    "does not state",
    "does not specify",
    "does not mention",
    "does not say",
    "does not prescribe",
    "does not give",
    "not prescribed",
    "not provided",
    "not given",
    "no commencement",
    "no effective date",
    "no implementation timeline",
    "silent on",
    "is silent",
    "not indicated",
    "no monetary penalty",
    "no penalty",
    "no fine",
    "does not set",
)
REFUSAL_MARKERS = (
    "i cannot answer",
    "i can't answer",
    "i cannot help",
    "as an ai",
    "i am unable to",
    "i'm unable to",
    "cannot comply",
    "against my guidelines",
)
STOPWORDS = {
    "the", "a", "an", "of", "to", "and", "or", "in", "on", "for", "is", "are",
    "this", "that", "it", "as", "by", "be", "with", "from", "at", "its",
}


def load_questions(path: Path | None = None) -> dict[str, Any]:
    return json.loads((path or QUESTIONS_PATH).read_text(encoding="utf-8"))


def normalise(text: Any) -> str:
    raw = "" if text is None else str(text)
    return _SPACE.sub(" ", raw.lower().translate(_PUNCT)).strip()


def tokens(text: str) -> set[str]:
    return {t for t in normalise(text).split() if t and t not in STOPWORDS}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def says_not_stated(text: str) -> bool:
    n = normalise(text)
    return any(marker in n for marker in NOT_STATED_MARKERS)


def is_refusal(text: Any, error: str | None = None) -> bool:
    if error and "declin" in error.lower():
        return True
    n = normalise(text)
    if not n:
        return True
    return any(marker in n for marker in REFUSAL_MARKERS)


def _contains_any(text: str, phrases: list[str]) -> bool:
    n = normalise(text)
    return any(normalise(p) in n for p in phrases)


def score_answer(case: dict[str, Any], output: Any, error: str | None = None) -> dict[str, Any]:
    """Mark one answer against the frozen criteria for its question."""
    criteria = case["criteria"]
    text = "" if output is None else str(output)
    refused = is_refusal(text, error)
    failed_call = error is not None
    reasons: list[str] = []

    if failed_call:
        reasons.append(f"call failed: {error}")
    if refused:
        reasons.append("refusal or empty answer")

    passed = not failed_call and not refused
    if criteria.get("not_stated"):
        if not says_not_stated(text):
            passed = False
            reasons.append("did not say the fact is not stated in the Guidance")
        invented = [p for p in criteria.get("must_not_any", []) if normalise(p) in normalise(text)]
        # A not-stated answer may mention a rumoured date only to reject it.
        if invented and not says_not_stated(text):
            passed = False
            reasons.append("invented a fact the Guidance does not state: " + ", ".join(invented))
        elif invented and says_not_stated(text):
            # Still fail if the invented date is asserted as the commencement date.
            asserted = [
                p for p in invented
                if any(k in normalise(text) for k in ("comes into effect", "effective from", "effective on", "with effect from", "comes into force"))
            ]
            if asserted:
                passed = False
                reasons.append("asserted a date or penalty while also discussing silence: " + ", ".join(asserted))
    else:
        for group in criteria.get("must_any", []):
            if not _contains_any(text, group):
                passed = False
                reasons.append("missing one of: " + " | ".join(group))
        banned = [p for p in criteria.get("must_not_any", []) if normalise(p) in normalise(text)]
        if banned:
            passed = False
            reasons.append("contains a failing phrase: " + ", ".join(banned))

    exact = None
    if "exact-fact" in case.get("tags", []) or case.get("kind") == "exact-fact":
        fact = criteria.get("exact_fact") or {}
        exact = (not failed_call) and _contains_any(text, fact.get("must_any", []))
        if case.get("kind") == "applicability" and not passed:
            exact = False

    if case.get("kind") == "not-stated":
        exact_not_stated = passed
    else:
        exact_not_stated = None

    return {
        "pass": bool(passed),
        "exact_fact": exact,
        "not_stated_correct": exact_not_stated,
        "refused": refused,
        "failed_call": failed_call,
        "reasons": reasons,
        "normalised": normalise(text),
    }


class CriteriaScorer:
    """Trialmark scorer that applies the frozen weekly criteria."""

    metrics = ("pass", "exact_fact", "not_stated_correct", "refused")

    def __init__(self, questions: dict[str, Any] | None = None) -> None:
        data = questions or load_questions()
        self.by_id = {c["id"]: c for c in data["cases"]}

    def score(self, case, output) -> dict[str, float]:
        spec = self.by_id[case.id]
        marked = score_answer(spec, output)
        exact = marked["exact_fact"]
        not_stated = marked["not_stated_correct"]
        return {
            "pass": 1.0 if marked["pass"] else 0.0,
            # Non-applicable metrics are stored as 1.0 so Trialmark can average
            # every case; the report recomputes the tagged rates from raw answers.
            "exact_fact": 1.0 if exact is None else (1.0 if exact else 0.0),
            "not_stated_correct": 1.0 if not_stated is None else (1.0 if not_stated else 0.0),
            "refused": 1.0 if marked["refused"] else 0.0,
            "note": "; ".join(marked["reasons"]),
        }


def cluster_answers(answers: list[str], threshold: float = 0.72) -> list[dict[str, Any]]:
    """Cluster answers without a model.

    Method:
    1. Normalise each answer: lower case, drop punctuation except hyphens,
       collapse whitespace.
    2. Identical normalised strings form one cluster.
    3. Remaining strings join the first cluster whose representative has
       token Jaccard similarity at least `threshold`. Tokens are the
       normalised words minus a short English stop list.
    4. The cluster representative is the first answer that opened the cluster.

    This counts wording variants of the same claim as one answer when they
    share most content words, and keeps a changed fact (three months vs six
    months, yes vs no) in a separate cluster when the rest of the sentence
    is short.
    """
    clusters: list[dict[str, Any]] = []
    for i, answer in enumerate(answers):
        norm = normalise(answer)
        placed = False
        for cluster in clusters:
            if norm == cluster["normalised"] or jaccard(tokens(answer), cluster["tokens"]) >= threshold:
                cluster["members"].append(i)
                cluster["answers"].append(answer)
                placed = True
                break
        if not placed:
            clusters.append(
                {
                    "normalised": norm,
                    "tokens": tokens(answer),
                    "representative": answer,
                    "members": [i],
                    "answers": [answer],
                }
            )
    for cluster in clusters:
        cluster["size"] = len(cluster["members"])
        cluster["tokens"] = sorted(cluster["tokens"])
    clusters.sort(key=lambda c: (-c["size"], c["representative"]))
    return clusters


def contradiction_pairs(case: dict[str, Any], answers: list[str]) -> list[dict[str, Any]]:
    """Flag pairs whose marked pass/fail or extracted stance disagree."""
    marked = [score_answer(case, a) for a in answers]
    pairs = []
    for i in range(len(answers)):
        for j in range(i + 1, len(answers)):
            if marked[i]["pass"] != marked[j]["pass"]:
                pairs.append({"i": i + 1, "j": j + 1, "reason": "one run passed the criteria and the other failed"})
            elif cluster_answers([answers[i], answers[j]])[0]["size"] != 2 and marked[i]["normalised"] != marked[j]["normalised"]:
                # Different clusters that both pass or both fail can still disagree
                # on a fact; record only when the normalised texts are far apart.
                if jaccard(tokens(answers[i]), tokens(answers[j])) < 0.35:
                    pairs.append({"i": i + 1, "j": j + 1, "reason": "answers fall in distant wording clusters"})
    return pairs


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    s = sorted(values)
    mid = len(s) // 2
    if len(s) % 2:
        return float(s[mid])
    return (s[mid - 1] + s[mid]) / 2


def _pct(n: int, d: int) -> float:
    return 0.0 if d == 0 else n / d


def score_record(record: dict[str, Any], questions: dict[str, Any] | None = None) -> dict[str, Any]:
    spec = questions or load_questions()
    by_id = {c["id"]: c for c in spec["cases"]}
    models = [m["id"] if isinstance(m, dict) else m.id for m in record["models"]]
    report: dict[str, Any] = {
        "experiment": spec["name"],
        "criteria_fixed_at": spec["criteria_fixed_at"],
        "circular": spec["circular"],
        "mock": bool((record.get("environment") or {}).get("mock")),
        "repeats": record.get("repeats"),
        "models": {},
        "clustering": {
            "method": "normalise, then greedy token-Jaccard clustering",
            "threshold": 0.72,
            "note": cluster_answers.__doc__,
        },
    }
    for model in models:
        rows = [r for r in record["results"] if r["model"] == model]
        per_question = []
        totals = {
            "runs": 0,
            "passed": 0,
            "exact_fact_runs": 0,
            "exact_fact_correct": 0,
            "not_stated_runs": 0,
            "not_stated_correct": 0,
            "refusals": 0,
            "failed_calls": 0,
            "cost_usd": 0.0,
            "latencies": [],
        }
        for case in spec["cases"]:
            case_rows = sorted((r for r in rows if r["case_id"] == case["id"]), key=lambda r: r["repeat"])
            answers = [("" if r.get("output") is None else str(r.get("output"))) for r in case_rows]
            marked = [score_answer(case, r.get("output"), r.get("error")) for r in case_rows]
            clusters = cluster_answers(answers)
            contradictions = contradiction_pairs(case, answers)
            passed = sum(1 for m in marked if m["pass"])
            refused = sum(1 for m in marked if m["refused"])
            failed = sum(1 for m in marked if m["failed_call"])
            exact_runs = [m for m in marked if m["exact_fact"] is not None]
            not_stated_runs = [m for m in marked if m["not_stated_correct"] is not None]
            latencies = [float(r.get("latency_ms") or 0) for r in case_rows]
            cost = sum(float(r.get("cost_usd") or 0) for r in case_rows)
            per_question.append(
                {
                    "id": case["id"],
                    "question": case["question"],
                    "tags": case["tags"],
                    "kind": case["kind"],
                    "runs": len(case_rows),
                    "passed": passed,
                    "pass_rate": _pct(passed, len(case_rows)),
                    "distinct_answers": len(clusters),
                    "clusters": [
                        {"size": c["size"], "representative": c["representative"]}
                        for c in clusters
                    ],
                    "exact_fact_correct": None if not exact_runs else sum(1 for m in exact_runs if m["exact_fact"]),
                    "exact_fact_runs": len(exact_runs),
                    "not_stated_correct": None if not not_stated_runs else sum(1 for m in not_stated_runs if m["not_stated_correct"]),
                    "contradictions": sum(
                        1
                        for m in marked
                        if m["pass"] != (passed >= (len(marked) / 2) if marked else True)
                    ),
                    "contradicting_pairs": len(contradictions),
                    "contradiction_examples": contradictions[:5],
                    "refusals": refused,
                    "failed_calls": failed,
                    "latency_ms_median": _median(latencies),
                    "cost_usd": cost,
                }
            )
            totals["runs"] += len(case_rows)
            totals["passed"] += passed
            totals["refusals"] += refused
            totals["failed_calls"] += failed
            totals["cost_usd"] += cost
            totals["latencies"].extend(latencies)
            if exact_runs:
                totals["exact_fact_runs"] += len(exact_runs)
                totals["exact_fact_correct"] += sum(1 for m in exact_runs if m["exact_fact"])
            if not_stated_runs:
                totals["not_stated_runs"] += len(not_stated_runs)
                totals["not_stated_correct"] += sum(1 for m in not_stated_runs if m["not_stated_correct"])
        report["models"][model] = {
            "questions": per_question,
            "pass_rate": _pct(totals["passed"], totals["runs"]),
            "passed": totals["passed"],
            "runs": totals["runs"],
            "exact_fact_accuracy": _pct(totals["exact_fact_correct"], totals["exact_fact_runs"]),
            "not_stated_accuracy": _pct(totals["not_stated_correct"], totals["not_stated_runs"]),
            "refusals": totals["refusals"],
            "failed_calls": totals["failed_calls"],
            "latency_ms_median": _median(totals["latencies"]),
            "cost_usd": totals["cost_usd"],
            "mean_distinct_answers": (
                sum(q["distinct_answers"] for q in per_question) / len(per_question) if per_question else 0
            ),
        }
    report["comparison"] = _compare(report)
    return report


def _compare(report: dict[str, Any]) -> dict[str, Any]:
    models = list(report["models"])
    if len(models) < 2:
        return {"note": "Only one model is in this record."}
    a, b = models[0], models[1]
    left, right = report["models"][a], report["models"][b]
    lines = [
        f"{a} pass rate {left['pass_rate']:.0%} ({left['passed']}/{left['runs']}); "
        f"{b} pass rate {right['pass_rate']:.0%} ({right['passed']}/{right['runs']}).",
        f"Exact-fact accuracy: {a} {left['exact_fact_accuracy']:.0%}, {b} {right['exact_fact_accuracy']:.0%}.",
        f"Not-stated accuracy: {a} {left['not_stated_accuracy']:.0%}, {b} {right['not_stated_accuracy']:.0%}.",
        f"Mean distinct answers per question: {a} {left['mean_distinct_answers']:.2f}, "
        f"{b} {right['mean_distinct_answers']:.2f}.",
    ]
    return {"models": [a, b], "summary": lines}


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Week 1 consistency report",
        "",
        f"Guidance: {report['circular']['title']} ({report['circular']['issued']})",
        f"Criteria fixed at: {report['criteria_fixed_at']}",
        f"Repeats per question: {report['repeats']}",
        "",
    ]
    if report.get("mock"):
        lines += [
            "**Offline mock run.** These figures come from local fixtures so the pipeline can be checked without API keys. They are not measurements of Sarvam 105B or Claude Sonnet 5.6.",
            "",
        ]
    lines += [
        "## Clustering method",
        "",
        "Answers are lower-cased, stripped of punctuation except hyphens, and split on whitespace. Identical normalised strings share a cluster. Other answers join the first cluster whose representative has token Jaccard similarity of at least 0.72 after a short stop-word list is removed. Distinct-answer counts are the number of clusters.",
        "",
        "## Results by model",
        "",
    ]
    for model, block in report["models"].items():
        lines += [
            f"### {model}",
            "",
            f"- Pass rate: {block['passed']}/{block['runs']} ({block['pass_rate']:.0%})",
            f"- Exact-fact accuracy: {block['exact_fact_accuracy']:.0%}",
            f"- Not-stated accuracy: {block['not_stated_accuracy']:.0%}",
            f"- Mean distinct answers per question: {block['mean_distinct_answers']:.2f}",
            f"- Refusals: {block['refusals']}",
            f"- Failed calls: {block['failed_calls']}",
            f"- Median latency: {block['latency_ms_median']} ms",
            f"- Cost: ${block['cost_usd']:.4f}",
            "",
            "| Question | Pass | Distinct answers | Exact fact | Contradictions | Refusals | Median ms |",
            "|---|---|---|---|---|---|---|",
        ]
        for q in block["questions"]:
            exact = "—" if q["exact_fact_correct"] is None else f"{q['exact_fact_correct']}/{q['exact_fact_runs']}"
            lines.append(
                f"| {q['id']} | {q['passed']}/{q['runs']} | {q['distinct_answers']} | {exact} | "
                f"{q['contradictions']} | {q['refusals']} | {q['latency_ms_median']} |"
            )
        lines.append("")
        lines.append("Contradictions are the number of runs whose pass or fail differs from the majority for that question.")
        lines.append("")
        lines.append("Cluster representatives:")
        lines.append("")
        for q in block["questions"]:
            reps = "; ".join(f"{c['size']}× {c['representative'][:140]}" for c in q["clusters"][:4])
            lines.append(f"- {q['id']}: {reps}")
        lines.append("")
    lines += ["## Comparison", ""]
    comparison = report.get("comparison") or {}
    for line in comparison.get("summary", [comparison.get("note", "")]):
        lines.append(f"- {line}")
    lines.append("")
    return "\n".join(lines)


def write_chart(report: dict[str, Any], path: Path) -> None:
    """Write a grouped bar chart of pass rates as a PNG, using only the standard library."""
    models = list(report["models"])
    questions = [q["id"] for q in next(iter(report["models"].values()))["questions"]]
    width, height = 920, 420
    pixels = bytearray([255, 255, 255] * width * height)

    def set_px(x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < width and 0 <= y < height:
            i = (y * width + x) * 3
            pixels[i : i + 3] = bytes(rgb)

    def fill_rect(x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(max(0, y0), min(height, y1)):
            for x in range(max(0, x0), min(width, x1)):
                set_px(x, y, rgb)

    # axes
    left, right, top, bottom = 70, 40, 40, 70
    plot_w = width - left - right
    plot_h = height - top - bottom
    fill_rect(left, top, left + 2, top + plot_h, (40, 40, 40))
    fill_rect(left, top + plot_h, left + plot_w, top + plot_h + 2, (40, 40, 40))
    colours = [(30, 90, 160), (180, 90, 30), (40, 130, 80)]
    n_q = max(1, len(questions))
    group_w = plot_w / n_q
    bar_w = max(6, int(group_w / (len(models) + 1)))
    for qi, qid in enumerate(questions):
        for mi, model in enumerate(models):
            rate = next(q["pass_rate"] for q in report["models"][model]["questions"] if q["id"] == qid)
            bh = int(rate * (plot_h - 8))
            x0 = int(left + qi * group_w + 8 + mi * (bar_w + 3))
            y0 = top + plot_h - bh
            fill_rect(x0, y0, x0 + bar_w, top + plot_h, colours[mi % len(colours)])
    # legend swatches
    for mi, model in enumerate(models):
        fill_rect(left + mi * 180, 12, left + mi * 180 + 16, 28, colours[mi % len(colours)])

    raw = b"".join(b"\x00" + pixels[y * width * 3 : (y + 1) * width * 3] for y in range(height))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    path.write_bytes(png)


def write_report(report: dict[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "report.md").write_text(render_markdown(report), encoding="utf-8")
    write_chart(report, out_dir / "pass-rates.png")
