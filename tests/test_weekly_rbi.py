import importlib.util
import json
import sys
from pathlib import Path

WEEK = Path(__file__).parent.parent / "experiments" / "weekly" / "2027-01-week1-rbi-sarvam-vs-claude"


_BARE = ("prompts", "mock_outputs", "scoring", "adapters", "run", "score")
_SAVED = {name: sys.modules.get(name) for name in _BARE}


def _load(name: str):
    """Load a week-1 module by path so it does not collide with the debit-hold demo."""
    if str(WEEK) not in sys.path:
        sys.path.insert(0, str(WEEK))
    module_name = f"week1_{name}"
    if module_name in sys.modules:
        return sys.modules[module_name]
    spec = importlib.util.spec_from_file_location(module_name, WEEK / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    # Local imports inside the week folder use the bare module names.
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


prompts = _load("prompts")
mock_outputs = _load("mock_outputs")
scoring = _load("scoring")
adapters = _load("adapters")
run = _load("run")
score = _load("score")

# Put the debit-hold demo modules back, so later tests still import that folder.
for _name, _module in _SAVED.items():
    if _module is None:
        sys.modules.pop(_name, None)
    else:
        sys.modules[_name] = _module
if sys.path and sys.path[0] == str(WEEK):
    sys.path.pop(0)

QUESTIONS = {c["id"]: c for c in scoring.load_questions()["cases"]}


def test_frozen_correct_answers_pass():
    for case_id, answer in mock_outputs.CORRECT.items():
        marked = scoring.score_answer(QUESTIONS[case_id], answer)
        assert marked["pass"], (case_id, marked["reasons"], answer)


def test_invented_effective_date_fails():
    marked = scoring.score_answer(QUESTIONS["q9"], "The Guidance comes into effect on 1 April 2027.")
    assert not marked["pass"]


def test_not_stated_effective_date_passes():
    marked = scoring.score_answer(
        QUESTIONS["q9"],
        "The effective date is not stated in the Guidance. It is dated 3 December 2026.",
    )
    assert marked["pass"]


def test_payments_bank_exclusion_fails():
    marked = scoring.score_answer(QUESTIONS["q2"], "No. Payments Banks are excluded from this Guidance.")
    assert not marked["pass"]


def test_three_months_is_required():
    assert scoring.score_answer(QUESTIONS["q4"], "Within three months of completion of the validation.")["exact_fact"]
    assert not scoring.score_answer(QUESTIONS["q4"], "Within six months of completion of the validation.")["pass"]


def test_clustering_groups_near_duplicates_and_splits_changed_facts():
    clusters = scoring.cluster_answers(
        [
            "Within three months of completion of the validation.",
            "Within three months of completion of the validation.",
            "Within six months of completion of the validation.",
        ]
    )
    assert len(clusters) == 2
    assert clusters[0]["size"] == 2


def test_mock_run_writes_a_report(tmp_path):
    out = tmp_path / "out"
    assert run.main(["--mock", "--score", "--output-dir", str(out)]) == 0
    record = json.loads((out / "run-record.json").read_text(encoding="utf-8"))
    assert record["repeats"] == 20
    assert len(record["results"]) == 10 * 20 * 2
    assert record["environment"]["criteria_hash"]
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert report["mock"] is True
    assert "mock-claude" in report["models"]
    assert (out / "report.md").read_text(encoding="utf-8").startswith("# Week 1 consistency report")
    png = (out / "pass-rates.png").read_bytes()
    assert png.startswith(b"\x89PNG")
    assert report["models"]["mock-claude"]["pass_rate"] > report["models"]["mock-sarvam"]["pass_rate"]
    q4 = next(q for q in report["models"]["mock-claude"]["questions"] if q["id"] == "q4")
    assert q4["contradictions"] == 1


def test_score_from_saved_record(tmp_path):
    out = tmp_path / "out"
    assert run.main(["--mock", "--output-dir", str(out)]) == 0
    assert score.main([str(out / "run-record.json")]) == 0
    assert (out / "report.md").exists()


def test_live_plan_without_yes_spends_nothing(capsys):
    assert run.main(["--models", "claude,sarvam"]) == 0
    printed = capsys.readouterr().out
    assert "Nothing run" in printed
    assert "claude-sonnet-5-6" in printed
    assert "sarvam-105b" in printed
