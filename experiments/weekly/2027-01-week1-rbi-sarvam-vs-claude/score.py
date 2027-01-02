#!/usr/bin/env python3
"""Score a saved weekly run record. Does not call a model.

    python3 experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/score.py \
        experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/out/run-record.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from scoring import score_record, write_report


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Score a saved week-1 run record.")
    p.add_argument("record", help="path to run-record.json")
    p.add_argument("--output-dir", default=None, help="where to write the report (default: beside the record)")
    args = p.parse_args(argv)
    record_path = Path(args.record)
    record = json.loads(record_path.read_text(encoding="utf-8"))
    out_dir = Path(args.output_dir) if args.output_dir else record_path.parent
    report = score_record(record)
    write_report(report, out_dir)
    print(f"Wrote {out_dir / 'report.md'}")
    print(f"Wrote {out_dir / 'report.json'}")
    print(f"Wrote {out_dir / 'pass-rates.png'}")
    for model, block in report["models"].items():
        print(f"{model}: pass {block['passed']}/{block['runs']} ({block['pass_rate']:.0%})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
