#!/usr/bin/env python3
"""Week 1 consistency run: Sarvam 105B vs Claude Sonnet 5.6 on the RBI MRM Guidance.

Offline:
    python3 experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/run.py --mock --score

Live (needs keys, and --yes before any paid call):
    python3 experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/run.py --yes --score
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

from trialmark import ModelEntry, PassMark, load_record, parse_test_set, run_trial

from adapters import (CLAUDE_CACHE_CONTROL, CLAUDE_CACHE_PRICING_SOURCE, AnthropicAdapter,
                      MockRunner, SarvamAdapter, claude_cost)
from prompts import SYSTEM_PROMPT, circular_text, user_prompt
from scoring import CriteriaScorer, load_questions, score_record, write_report

QUESTIONS = load_questions()
PASS_MARK = PassMark(
    metric="pass",
    tolerance_points=5,
    floors={"exact_fact": 0.70, "not_stated_correct": 0.50},
    choose="best",
)
INR_PER_USD = 93.67  # open.er-api.com, 2 January 2027
CLAUDE_ID = "claude-sonnet-5-6"
SARVAM_ID = "sarvam-105b"


def criteria_hash() -> str:
    payload = [
        {"id": c["id"], "question": c["question"], "reference": c["reference"], "criteria": c["criteria"]}
        for c in QUESTIONS["cases"]
    ]
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def build_test_set():
    circular = circular_text()
    cases = []
    for case in QUESTIONS["cases"]:
        cases.append(
            {
                "id": case["id"],
                "input": user_prompt(case["question"], circular),
                "reference": case["reference"],
                "tags": case["tags"],
            }
        )
    return parse_test_set(
        {
            "name": QUESTIONS["name"],
            "version": QUESTIONS["version"],
            "description": QUESTIONS["description"],
            "cases": cases,
        }
    )


def selected_models(requested: list[str] | None, mock: bool) -> list[str]:
    if mock:
        return requested or ["mock-claude", "mock-sarvam"]
    if requested:
        return requested
    models = []
    if os.environ.get("ANTHROPIC_API_KEY"):
        models.append("claude")
    if os.environ.get("SARVAM_API_KEY"):
        models.append("sarvam")
    return models or ["claude", "sarvam"]


def model_entries(names: list[str], mock: bool, cache: bool = True) -> tuple[list[ModelEntry], dict]:
    runners = {}
    entries = []
    if mock:
        runners["mock"] = MockRunner()
        for name in names:
            entries.append(ModelEntry(id=name, provider="mock", runner="mock", settings={"max_tokens": 4096}))
        return entries, runners
    for name in names:
        if name in ("claude", CLAUDE_ID):
            runners["anthropic"] = AnthropicAdapter(prompt_cache=cache)
            entries.append(
                ModelEntry(
                    id=CLAUDE_ID,
                    provider="anthropic",
                    runner="anthropic",
                    settings={
                        "max_tokens": 4096,
                        "effort": "medium",
                        "prompt_cache": cache,
                        "system": SYSTEM_PROMPT,
                        "expected_output_tokens": 400,
                        "pricing": {"input": 2.0, "output": 10.0, "cache_read": 0.10, "cache_write": 2.50},
                    },
                )
            )
        elif name in ("sarvam", SARVAM_ID):
            runners["sarvam"] = SarvamAdapter()
            entries.append(
                ModelEntry(
                    id=SARVAM_ID,
                    provider="sarvam",
                    runner="sarvam",
                    settings={
                        "max_tokens": 4096,
                        "temperature": 1.0,
                        "reasoning_effort": "low",
                        "expected_output_tokens": 800,
                        "inr_per_usd": INR_PER_USD,
                        "weights": "Sarvam-105B-1711",
                    },
                )
            )
        else:
            raise ValueError(f"Unknown model '{name}'. Use claude, sarvam, mock-claude or mock-sarvam.")
    return entries, runners


def estimate_text(entries: list[ModelEntry], runners: dict, test_set, repeats: int) -> str:
    lines = []
    for entry in entries:
        runner = runners[entry.runner]
        per = []
        for case in test_set.cases:
            estimate = getattr(runner, "estimate_cost", None)
            per.append(estimate(entry, case) if callable(estimate) else None)
        if any(v is None for v in per):
            lines.append(f"  {entry.id}: cost unknown")
        else:
            total = sum(per) * repeats
            lines.append(f"  {entry.id}: about ${total:.2f} for {len(test_set.cases) * repeats} calls")
    return "\n".join(lines)


def plan_text(args, names: list[str], test_set, estimate: str) -> str:
    calls = len(test_set.cases) * args.runs * len(names)
    mode = "offline mock" if args.mock else "live"
    lines = [
        f"Plan: {mode} weekly consistency run",
        f"  Guidance: {QUESTIONS['circular']['title']} ({QUESTIONS['circular']['issued']})",
        f"  Questions: {len(test_set.cases)}",
        f"  Repeats: {args.runs}",
        f"  Models: {', '.join(names)}",
        f"  Calls: {calls}",
        f"  Criteria hash: {criteria_hash()}",
        f"  Pass mark: metric=pass, floors exact_fact>=0.70 and not_stated_correct>=0.50, choose=best",
        "Settings:",
        "  identical system prompt and user prompt for every model and repeat",
        "  circular text is in the user message",
        f"  Claude {CLAUDE_ID}: effort=medium, max_tokens=4096, temperature omitted (API rejects sampling parameters)",
        f"  Claude prompt caching: {'on (5-minute TTL)' if args.cache and not args.mock else 'off'}",
        f"  Sarvam {SARVAM_ID} (weights 105B-1711): temperature=1.0, reasoning_effort=low, max_tokens=4096",
        estimate,
    ]
    if args.mock:
        lines.append("Nothing is spent: --mock uses local fixtures.")
    else:
        lines.append("Live calls spend API credit. Add --yes to run them.")
    return "\n".join(line for line in lines if line)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Run the week-1 RBI consistency experiment.")
    p.add_argument("--mock", action="store_true", help="offline fixtures; no API key and no spend")
    p.add_argument("--yes", action="store_true", help="call live models and spend the estimated cost")
    p.add_argument("--runs", type=int, default=20, help="identical repeats per question (default 20)")
    p.add_argument("--models", help="comma-separated: claude,sarvam or mock-claude,mock-sarvam")
    p.add_argument("--cache", action=argparse.BooleanOptionalAction, default=True,
                   help="cache Claude's system prompt and Guidance prefix (default: --cache; use --no-cache to disable)")
    p.add_argument("--concurrency", type=int, default=1)
    p.add_argument("--output-dir", default=str(HERE / "out"))
    p.add_argument("--from-record", help="score a saved run record and do not call a model")
    p.add_argument("--score", action="store_true", help="write the consistency report after the run")
    p.add_argument("--write-testset", action="store_true", help="write testset.json with the frozen prompts")
    return p.parse_args(argv)


def write_testset() -> Path:
    ts = build_test_set()
    payload = {
        "name": ts.name,
        "version": ts.version,
        "description": ts.description,
        "cases": [
            {"id": c.id, "input": c.input, "reference": c.reference, "tags": list(c.tags)}
            for c in ts.cases
        ],
    }
    path = HERE / "testset.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.runs < 1:
        print("runs must be at least 1.", file=sys.stderr)
        return 2
    if args.write_testset:
        path = write_testset()
        print(f"Wrote {path}")
        return 0

    out_dir = Path(args.output_dir)
    if args.from_record:
        record = load_record(args.from_record)
        report = score_record(record.to_dict())
        write_report(report, out_dir)
        print(f"Scored {args.from_record}")
        print(f"Report: {out_dir / 'report.md'}")
        return 0

    names = selected_models(
        [m.strip() for m in args.models.split(",")] if args.models else None,
        args.mock,
    )
    test_set = build_test_set()
    entries, runners = model_entries(names, args.mock, cache=args.cache)
    print(plan_text(args, [e.id for e in entries], test_set, estimate_text(entries, runners, test_set, args.runs)))

    if not args.mock and not args.yes:
        missing = []
        if any(e.provider == "anthropic" for e in entries) and not os.environ.get("ANTHROPIC_API_KEY"):
            missing.append("ANTHROPIC_API_KEY")
        if any(e.provider == "sarvam" for e in entries) and not os.environ.get("SARVAM_API_KEY"):
            missing.append("SARVAM_API_KEY")
        if missing:
            print("Missing environment variables: " + ", ".join(missing))
        print("\nNothing run. Add --yes to call the models, or --mock for the offline fixtures.")
        return 0

    print("The pass mark and criteria hash are fixed now.")
    try:
        record = run_trial(
            test_set,
            PASS_MARK,
            entries,
            runners=runners,
            scorers=[CriteriaScorer(QUESTIONS)],
            repeats=args.runs,
            concurrency=1 if args.mock else args.concurrency,
            environment={
                "experiment": "2027-01-week1-rbi-sarvam-vs-claude",
                "circular": QUESTIONS["circular"]["title"],
                "circular_reference": QUESTIONS["circular"]["reference"],
                "criteria_fixed_at": QUESTIONS["criteria_fixed_at"],
                "criteria_hash": criteria_hash(),
                "mock": args.mock,
                "system_prompt": SYSTEM_PROMPT,
                "claude_settings": {
                    "model": CLAUDE_ID,
                    "effort": "medium",
                    "max_tokens": 4096,
                    "temperature": None,
                    "prompt_cache": {
                        "enabled": bool(args.cache and not args.mock),
                        "cache_control": dict(CLAUDE_CACHE_CONTROL) if args.cache and not args.mock else None,
                        "ttl": "5m" if args.cache and not args.mock else None,
                        "breakpoint": "end of Guidance text in user message; system prompt is included; question is uncached",
                        "source": CLAUDE_CACHE_PRICING_SOURCE,
                    },
                },
                "sarvam_settings": {
                    "model": SARVAM_ID,
                    "weights": "Sarvam-105B-1711",
                    "temperature": 1.0,
                    "reasoning_effort": "low",
                    "max_tokens": 4096,
                    "endpoint": "https://api.sarvam.ai/v2/chat/completions",
                },
                "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            },
        )
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    usage_rows = record.environment.get("request_usage")
    if usage_rows:
        keys = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
        claude_rows = [u for u in usage_rows if u["model"] == CLAUDE_ID]
        totals = {k: sum(u[k] for u in claude_rows) for k in keys}
        entry = next(e for e in entries if e.id == CLAUDE_ID)
        usd = claude_cost(entry.settings["pricing"], totals)
        record.environment["claude_cache_usage"] = {
            "calls": len(claude_rows),
            **totals,
            "cost_usd": usd,
            "cost_inr": usd * INR_PER_USD,
            "inr_per_usd": INR_PER_USD,
        }
    out_dir.mkdir(parents=True, exist_ok=True)
    record_path = out_dir / "run-record.json"
    record.save(record_path)
    print(f"Saved {record_path}")
    failed = [r for r in record.results if r.error]
    if failed:
        print(f"Failed calls: {len(failed)}")
        for result in failed[:8]:
            print(f"  ! {result.model} {result.case_id} run {result.repeat + 1}: {result.error}")
    if args.score:
        report = score_record(record.to_dict())
        write_report(report, out_dir)
        print(f"Report: {out_dir / 'report.md'}")
        print(f"Chart: {out_dir / 'pass-rates.png'}")
        for model, block in report["models"].items():
            print(f"{model}: pass {block['passed']}/{block['runs']} ({block['pass_rate']:.0%})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
