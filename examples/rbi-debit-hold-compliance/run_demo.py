#!/usr/bin/env python3
"""Run the RBI debit-hold extraction demo through Trialmark and write a scorecard.

Offline:
    python3 examples/rbi-debit-hold-compliance/run_demo.py --mock

Live (needs a key, and --yes before any paid call):
    python3 examples/rbi-debit-hold-compliance/run_demo.py --provider anthropic
    python3 examples/rbi-debit-hold-compliance/run_demo.py --provider anthropic --yes
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from trialmark import ModelEntry, PassMark, load_record, parse_test_set, run_trial

from extract import CheckerRunner, ExtractionRunner
from metrics import example_pair, score_bank_runs, score_control_runs, summarise_bank, summarise_control
from prompts import extraction_prompt
from scorer import DebitHoldScorer
from scorecard import render_html, render_markdown

SOURCE = "https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13763"
PASS_MARK = PassMark(
    metric="fully_correct",
    tolerance_points=0,
    floors={"recall": 1.0, "applies_correct": 1.0, "deadlines": 1.0},
    choose="best",
)


def bank_test_set():
    return parse_test_set(
        {
            "name": "rbi-debit-hold-commercial-bank",
            "version": "2026-11-27",
            "description": "Extract obligations from RBI/2026-27/311 for a commercial bank.",
            "cases": [
                {
                    "id": "commercial-bank",
                    "input": extraction_prompt("Commercial bank"),
                    "reference": {"applies": True, "obligations": 8},
                    "tags": ["applies", "commercial-bank"],
                }
            ],
        }
    )


def control_test_set():
    return parse_test_set(
        {
            "name": "rbi-debit-hold-nbfc-control",
            "version": "2026-11-27",
            "description": "This circular should not be applied to an NBFC.",
            "cases": [
                {
                    "id": "nbfc-control",
                    "input": extraction_prompt("NBFC"),
                    "reference": {"applies": False, "obligations": 0},
                    "tags": ["control", "nbfc"],
                }
            ],
        }
    )


def checker_test_set(bank_results):
    cases = []
    for result in sorted(bank_results, key=lambda r: r.repeat):
        output = result.output if isinstance(result.output, str) else json.dumps(result.output, ensure_ascii=False)
        cases.append(
            {
                "id": f"check-run-{result.repeat + 1}",
                "input": output or "",
                "reference": {"applies": True, "obligations": 8},
                "tags": ["checker", "commercial-bank"],
            }
        )
    return parse_test_set(
        {
            "name": "rbi-debit-hold-checker",
            "version": "2026-11-27",
            "cases": cases,
        }
    )


def default_model(provider: str) -> str:
    if provider == "openai":
        return os.environ.get("TRIALMARK_MODEL", "gpt-4o-mini")
    return os.environ.get("TRIALMARK_MODEL", "claude-sonnet-5-5")


def detect_provider(requested: str | None) -> str:
    if requested:
        return requested
    env = os.environ.get("TRIALMARK_PROVIDER")
    if env:
        return env
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    return "anthropic"


def write_test_sets() -> None:
    bank = {
        "name": "rbi-debit-hold-commercial-bank",
        "version": "2026-11-27",
        "description": "Extract obligations from RBI/2026-27/311 for a commercial bank.",
        "cases": [
            {
                "id": "commercial-bank",
                "input": extraction_prompt("Commercial bank"),
                "reference": {"applies": True, "obligations": 8},
                "tags": ["applies", "commercial-bank"],
            }
        ],
    }
    control = {
        "name": "rbi-debit-hold-nbfc-control",
        "version": "2026-11-27",
        "description": "This circular should not be applied to an NBFC.",
        "cases": [
            {
                "id": "nbfc-control",
                "input": extraction_prompt("NBFC"),
                "reference": {"applies": False, "obligations": 0},
                "tags": ["control", "nbfc"],
            }
        ],
    }
    (HERE / "testset.json").write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (HERE / "control-testset.json").write_text(json.dumps(control, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def plan_text(args, provider: str, model: str) -> str:
    bank_calls = args.runs
    control_calls = args.control_runs
    checker_calls = args.runs if args.checker else 0
    total = bank_calls + control_calls + checker_calls
    mode = "offline mock" if args.mock else f"live {provider} model {model}"
    lines = [
        f"Plan: {mode}",
        f"  {bank_calls} identical commercial-bank extractions",
        f"  {control_calls} NBFC applicability control runs, reported separately",
    ]
    if args.checker:
        lines.append(f"  {checker_calls} optional review passes, scored separately")
    lines.append(f"  {total} calls in total")
    if args.mock:
        lines.append("Nothing is spent: --mock uses local fixtures.")
    else:
        lines.append("Live calls spend API credit. Add --yes to run them.")
    return "\n".join(lines)


def run_bank(args, provider: str, model: str, mock: bool):
    runner = ExtractionRunner(mock=mock, provider=provider, temperature=args.temperature)
    settings = {"temperature": args.temperature, "max_tokens": 32000, "expected_output_tokens": 4000}
    return run_trial(
        bank_test_set(),
        PASS_MARK,
        [ModelEntry(id=model if not mock else "mock-extractor", provider=provider if not mock else "mock", settings=settings, runner="extract")],
        runners={"extract": runner},
        scorers=[DebitHoldScorer()],
        repeats=args.runs,
        concurrency=1 if mock else args.concurrency,
        environment={
            "demo": "rbi-debit-hold-compliance",
            "circular": "RBI/2026-27/311",
            "mock": mock,
            "temperature": args.temperature,
        },
    )


def run_control(args, provider: str, model: str, mock: bool):
    runner = ExtractionRunner(mock=mock, provider=provider, temperature=args.temperature)
    settings = {"temperature": args.temperature, "max_tokens": 8000, "expected_output_tokens": 800}
    return run_trial(
        control_test_set(),
        PassMark(metric="fully_correct", choose="best"),
        [ModelEntry(id=model if not mock else "mock-extractor", provider=provider if not mock else "mock", settings=settings, runner="extract")],
        runners={"extract": runner},
        scorers=[DebitHoldScorer()],
        repeats=args.control_runs,
        concurrency=1,
        environment={"demo": "rbi-debit-hold-compliance", "control": "nbfc", "mock": mock},
    )


def run_checker(args, provider: str, model: str, mock: bool, bank_record):
    runner = CheckerRunner(mock=mock, provider=provider, temperature=args.temperature)
    settings = {"temperature": args.temperature, "max_tokens": 32000, "expected_output_tokens": 4000}
    return run_trial(
        checker_test_set(bank_record.results),
        PASS_MARK,
        [ModelEntry(id=model if not mock else "mock-checker", provider=provider if not mock else "mock", settings=settings, runner="checker")],
        runners={"checker": runner},
        scorers=[DebitHoldScorer()],
        repeats=1,
        concurrency=1 if mock else args.concurrency,
        environment={"demo": "rbi-debit-hold-compliance", "pass": "checker", "mock": mock},
    )


def write_outputs(out_dir: Path, summary, control, example, meta, checked=None) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "scorecard.md").write_text(render_markdown(summary, control, example, meta, checked), encoding="utf-8")
    (out_dir / "scorecard.html").write_text(render_html(summary, control, example, meta, checked), encoding="utf-8")
    payload = {"summary": summary, "control": control, "example": example, "meta": meta, "checked": checked}
    (out_dir / "metrics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Run the RBI debit-hold compliance demo and write a scorecard.")
    p.add_argument("--mock", action="store_true", help="offline fixtures; no API key and no spend")
    p.add_argument("--yes", action="store_true", help="call a live model and spend the estimated cost")
    p.add_argument("--runs", type=int, default=20, help="identical commercial-bank extractions (default 20)")
    p.add_argument("--control-runs", type=int, default=2, help="NBFC control runs, reported separately (default 2)")
    p.add_argument("--checker", action="store_true", help="also run the optional single-pass review")
    p.add_argument("--provider", choices=["anthropic", "openai"], help="live model provider")
    p.add_argument("--model", help="live model id")
    p.add_argument("--temperature", type=float, default=0.0)
    p.add_argument("--concurrency", type=int, default=1)
    p.add_argument("--output-dir", default=str(HERE / "out"), help="where to write the record and scorecard")
    p.add_argument("--from-record", help="rebuild the scorecard from a saved bank run record")
    p.add_argument("--write-test-sets", action="store_true", help="write testset.json and control-testset.json")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.runs < 1 or args.control_runs < 1:
        print("runs and control-runs must be at least 1.", file=sys.stderr)
        return 2
    if args.write_test_sets:
        write_test_sets()
        print(f"Wrote {HERE / 'testset.json'} and {HERE / 'control-testset.json'}")
        return 0

    out_dir = Path(args.output_dir)
    provider = detect_provider(args.provider)
    model = args.model or default_model(provider)
    print(plan_text(args, provider, model))

    if args.from_record:
        bank_record = load_record(args.from_record)
        control_path = out_dir / "control-record.json"
        control_record = load_record(control_path) if control_path.exists() else None
        checker_record = None
    else:
        if not args.mock and not args.yes:
            print("\nNothing run. Add --yes to call the model, or --mock for the offline fixtures.")
            return 0
        print("The pass mark is fixed now.")
        bank_record = run_bank(args, provider, model, args.mock)
        control_record = run_control(args, provider, model, args.mock)
        checker_record = run_checker(args, provider, model, args.mock, bank_record) if args.checker else None
        for record in (bank_record, control_record, checker_record):
            if record is None:
                continue
            for result in record.results:
                if result.error:
                    print(f"  ! {result.model} {result.case_id} run {result.repeat + 1}: {result.error}")
        out_dir.mkdir(parents=True, exist_ok=True)
        bank_record.save(out_dir / "run-record.json")
        control_record.save(out_dir / "control-record.json")
        if checker_record:
            checker_record.save(out_dir / "checker-record.json")

    bank_scored = score_bank_runs(sorted(bank_record.results, key=lambda r: r.repeat))
    summary = summarise_bank(bank_scored)
    if control_record is None:
        control = {"runs": 0, "correct": 0, "details": []}
    else:
        control = summarise_control(score_control_runs(sorted(control_record.results, key=lambda r: r.repeat)))
    checked = None
    if checker_record is not None:
        checked = summarise_bank(score_bank_runs(sorted(checker_record.results, key=lambda r: r.repeat)))
    example = example_pair(bank_scored)
    meta = {
        "mock": args.mock or (bank_record.environment or {}).get("mock"),
        "mode_label": "Offline mock run" if (args.mock or (bank_record.environment or {}).get("mock")) else "Live model run",
        "source": SOURCE,
        "model": bank_record.models[0].id,
        "provider": bank_record.models[0].provider,
        "temperature": args.temperature,
        "test_date": date.today().isoformat(),
        "settings": f"{bank_record.repeats} repeats, concurrency {1 if args.mock else args.concurrency}, caching off, fresh call each run",
    }
    write_outputs(out_dir, summary, control, example, meta, checked)
    print(f"\nSaved {out_dir / 'run-record.json'}")
    print(f"Scorecard: {out_dir / 'scorecard.md'}")
    print(f"First run: {summary['headline']['first_run_found']}/8 obligations.")
    print(f"Fully correct: {summary['headline']['fully_correct_runs']}/{summary['headline']['runs']} runs.")
    print(summary["headline"]["finding"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
