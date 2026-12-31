import json
import sys
from pathlib import Path

from trialmark.cli import main as trialmark_main

DEMO = Path(__file__).parent.parent / "examples" / "rbi-debit-hold-compliance"
sys.path.insert(0, str(DEMO))

from metrics import summarise_bank, score_bank_runs  # noqa: E402
from mock_outputs import NBFC_CONTROL, PERFECT, bank_output  # noqa: E402
from scorer import score_bank, score_control  # noqa: E402


def test_perfect_extraction_is_fully_correct():
    detail = score_bank(json.dumps(PERFECT))
    assert detail["fully_correct"]
    assert detail["recall"] == 1
    assert detail["deadline_accuracy"] == 1
    assert detail["owner_accuracy"] == 1
    assert detail["checkpoints"]["C3"]["ok"]
    assert detail["checkpoints"]["C4"]["ok"]
    assert detail["checkpoints"]["C8"]["ok"]
    assert detail["checkpoints"]["C9"]["ok"]


def test_missing_record_keeping_drops_recall():
    detail = score_bank(json.dumps(bank_output(15)))
    assert detail["obligations"]["O7"]["status"] == "missing"
    assert detail["recall"] == 0.875
    assert not detail["fully_correct"]


def test_unconditional_day_31_release_is_wrong_detail():
    detail = score_bank(json.dumps(bank_output(16)))
    assert detail["obligations"]["O6"]["found"]
    assert detail["obligations"]["O6"]["status"] == "wrong"
    assert not detail["checkpoints"]["C8"]["ok"]


def test_working_days_are_not_accepted_for_the_decision_deadline():
    detail = score_bank(json.dumps(bank_output(17)))
    assert not detail["checkpoints"]["C4"]["ok"]
    assert detail["checkpoints"]["C3"]["ok"]


def test_circular_wording_for_the_customer_clock_is_accepted():
    data = json.loads(json.dumps(PERFECT))
    data["obligations"][1]["timing"] = (
        "Promptly if notified digitally; otherwise by the end of the next working day. "
        "The customer has 7 calendar days from the date of debit hold to explain."
    )
    data["obligations"][1]["conditions"] = "Digital notice if a mobile number or email address is on record."
    data["obligations"][1]["supporting_quote"] = "within seven calendar days' time from the date of debit hold"
    detail = score_bank(json.dumps(data))
    assert detail["obligations"]["O2"]["status"] == "correct"
    assert detail["checkpoints"]["C3"]["ok"]
    assert detail["fully_correct"]


def test_two_seven_day_clocks_are_scored_separately():
    detail = score_bank(json.dumps(PERFECT))
    assert detail["checkpoints"]["C3"]["answer"] != detail["checkpoints"]["C4"]["answer"]
    assert detail["checkpoints"]["C3"]["ok"] and detail["checkpoints"]["C4"]["ok"] and detail["checkpoints"]["C5"]["ok"]


def test_invented_freeze_rule_counts_as_unsupported():
    detail = score_bank(json.dumps(bank_output(19)))
    assert detail["unsupported"]
    assert not detail["fully_correct"]


def test_invalid_json_is_a_failed_run():
    detail = score_bank("not json")
    assert detail["failed"]
    assert detail["recall"] == 0


def test_nbfc_control_expects_the_circular_does_not_apply():
    detail = score_control(json.dumps(NBFC_CONTROL))
    assert detail["fully_correct"]
    bad = score_control(json.dumps(PERFECT))
    assert not bad["fully_correct"]


def test_consistency_metrics_on_fixture_runs():
    class R:
        def __init__(self, repeat, output):
            self.repeat = repeat
            self.output = output
            self.error = None

    results = [R(i, json.dumps(bank_output(i + 1))) for i in range(20)]
    summary = summarise_bank(score_bank_runs(results))
    assert summary["headline"]["first_run_found"] == 8
    assert summary["headline"]["fully_correct_runs"] == 14
    assert summary["recall"]["intermittent"] == ["O4", "O7"] or set(summary["recall"]["intermittent"]) == {"O4", "O7"}
    assert summary["deadlines"]["total"] == 200
    assert summary["owners"]["average_drift"] > 0
    assert summary["hallucinations"]["unsupported"] >= 1


def test_mock_demo_writes_a_scorecard(tmp_path):
    from run_demo import main

    out = tmp_path / "out"
    assert main(["--mock", "--output-dir", str(out)]) == 0
    scorecard = (out / "scorecard.md").read_text(encoding="utf-8")
    assert "RBI/2026-27/311" in scorecard
    assert "Fully correct across repeated tests: 14/20" in scorecard
    assert (out / "scorecard.html").exists()
    assert (out / "run-record.json").exists()
    assert (out / "control-record.json").exists()
    record = json.loads((out / "run-record.json").read_text(encoding="utf-8"))
    assert record["repeats"] == 20
    assert len(record["results"]) == 20
    assert "RBI debit-hold circular" in scorecard


def test_anthropic_live_call_does_not_send_temperature():
    from extract import ExtractionRunner
    from trialmark import ModelEntry, RunOutput
    from trialmark.testset import Case

    seen = {}

    class FakeInner:
        def run(self, model, case):
            seen["extra"] = dict(model.settings.get("extra") or {})
            return RunOutput(output="{}")

    runner = ExtractionRunner(mock=False, provider="anthropic", temperature=0.0)
    runner._inner = FakeInner()
    runner.run(
        ModelEntry(id="claude-sonnet-5-5", settings={}, runner="extract"),
        Case(id="c", input="prompt", reference="", tags=()),
    )
    assert "temperature" not in seen["extra"]


def test_failed_live_calls_are_reported_on_the_scorecard():
    from metrics import score_bank_runs, summarise_bank
    from scorecard import render_markdown, takeaway

    class R:
        def __init__(self, repeat):
            self.repeat = repeat
            self.output = None
            self.error = "BadRequestError: temperature is not supported"

    summary = summarise_bank(score_bank_runs([R(i) for i in range(20)]))
    assert summary["failed_runs"] == list(range(1, 21))
    assert "Every call failed" in summary["headline"]["finding"]
    text = render_markdown(
        summary,
        {"runs": 2, "correct": 0, "details": []},
        {"kind": "empty"},
        {"mode_label": "Live model run", "source": "", "model": "m", "provider": "anthropic", "temperature": 0, "test_date": "2026-12-30", "settings": ""},
    )
    assert "Failed calls: 20 of 20" in text
    assert "Fix the failed calls first" in takeaway(summary)


def test_trialmark_validate_generated_set():
    # The committed test set is optional until --write-test-sets; generate if needed.
    testset = DEMO / "testset.json"
    if not testset.exists():
        from run_demo import write_test_sets

        write_test_sets()
    assert trialmark_main(["validate", str(testset)]) == 0
