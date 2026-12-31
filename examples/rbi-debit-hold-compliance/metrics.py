"""The four multi-run consistency metrics, plus the strict all-runs check."""

from __future__ import annotations

from collections import Counter
from typing import Any

from scorer import CHECKPOINTS, OBLIGATION_IDS, OBLIGATIONS, score_bank, score_control


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def score_bank_runs(results: list[Any]) -> list[dict[str, Any]]:
    scored = []
    for result in results:
        detail = score_bank(result.output, error=result.error)
        detail["repeat"] = result.repeat
        detail["run_number"] = result.repeat + 1
        detail["output"] = result.output
        detail["error"] = result.error
        scored.append(detail)
    return scored


def score_control_runs(results: list[Any]) -> list[dict[str, Any]]:
    scored = []
    for result in results:
        detail = score_control(result.output, error=result.error)
        detail["repeat"] = result.repeat
        detail["run_number"] = result.repeat + 1
        detail["output"] = result.output
        detail["error"] = result.error
        scored.append(detail)
    return scored


def recall_consistency(scored: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(scored)
    per_run = [s["recall"] for s in scored]
    per_obligation = {}
    dropped = []
    for spec in OBLIGATIONS:
        oid = spec["id"]
        found = sum(1 for s in scored if s["obligations"][oid]["found"])
        per_obligation[oid] = {"found_in": found, "runs": n, "rate": found / n if n else 0.0, "title": spec["title"]}
        if 0 < found < n:
            dropped.append(oid)
        elif found == 0:
            dropped.append(oid)
    return {
        "average": _mean(per_run),
        "worst": min(per_run) if per_run else 0.0,
        "best": max(per_run) if per_run else 0.0,
        "per_run": per_run,
        "per_obligation": per_obligation,
        "intermittent": [oid for oid in dropped if 0 < per_obligation[oid]["found_in"] < n],
        "never_found": [oid for oid in dropped if per_obligation[oid]["found_in"] == 0],
        "target_met": all(s["recall"] == 1.0 for s in scored) and n > 0,
    }


def deadline_stability(scored: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(scored)
    total = 10 * n
    correct = sum(1 for s in scored for c in s["checkpoints"].values() if c["ok"])
    per_checkpoint = {}
    for spec in CHECKPOINTS:
        cid = spec["id"]
        answers = [s["checkpoints"][cid]["answer"] if not s["failed"] else "missing" for s in scored]
        # Missing is one answer. Stability uses the most common recorded answer.
        counts = Counter(answers)
        top_answer, top_n = counts.most_common(1)[0] if counts else ("missing", 0)
        exact = sum(1 for s in scored if s["checkpoints"][cid]["ok"])
        per_checkpoint[cid] = {
            "label": spec["label"],
            "exact_match": exact / n if n else 0.0,
            "stability": top_n / n if n else 0.0,
            "most_common_answer": top_answer,
        }
    return {
        "exact_match": correct / total if total else 0.0,
        "correct": correct,
        "total": total,
        "per_checkpoint": per_checkpoint,
    }


def owner_drift(scored: list[dict[str, Any]]) -> dict[str, Any]:
    per_obligation = {}
    drifts = []
    accuracies = []
    for spec in OBLIGATIONS:
        oid = spec["id"]
        owners = [s["obligations"][oid]["owner"] for s in scored if s["obligations"][oid]["found"] and s["obligations"][oid]["owner"]]
        if not owners:
            per_obligation[oid] = {"drift": None, "accuracy": None, "most_common_owner": None, "found_in": 0}
            continue
        counts = Counter(owners)
        top_owner, top_n = counts.most_common(1)[0]
        drift = 1.0 - (top_n / len(owners))
        correct = sum(1 for s in scored if s["obligations"][oid]["found"] and s["obligations"][oid]["owner_ok"])
        accuracy = correct / len(owners)
        per_obligation[oid] = {
            "drift": drift,
            "accuracy": accuracy,
            "most_common_owner": top_owner,
            "expected_owner": spec["owner"],
            "found_in": len(owners),
        }
        drifts.append(drift)
        accuracies.append(accuracy)
    return {
        "average_drift": _mean(drifts) if drifts else None,
        "average_accuracy": _mean(accuracies) if accuracies else None,
        "per_obligation": per_obligation,
    }


def hallucination_rate(scored: list[dict[str, Any]]) -> dict[str, Any]:
    valid = [s for s in scored if not s["failed"]]
    extracted = sum(s["extracted_count"] for s in valid)
    unsupported = sum(len(s["unsupported"]) for s in valid)
    altered = sum(len(s["altered"]) for s in valid)
    return {
        "rate": (unsupported / extracted) if extracted else None,
        "unsupported": unsupported,
        "extracted": extracted,
        "altered_conditions": altered,
        "valid_runs": len(valid),
        "failed_runs": len(scored) - len(valid),
    }


def headline(scored: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(scored)
    fully = sum(1 for s in scored if s["fully_correct"])
    first = scored[0] if scored else None
    first_found = 0
    if first and not first["failed"]:
        first_found = sum(1 for o in first["obligations"].values() if o["found"])
    finding = _finding(scored)
    return {
        "runs": n,
        "fully_correct_runs": fully,
        "first_run_found": first_found,
        "finding": finding,
    }


def _finding(scored: list[dict[str, Any]]) -> str:
    if not scored:
        return "No runs were scored."
    failed = [s for s in scored if s["failed"]]
    if failed and len(failed) == len(scored):
        reason = next((s.get("error") or s.get("reason") for s in failed if s.get("error") or s.get("reason")), "no usable answer")
        return f"Every call failed, so no obligations could be scored. First error: {reason}"
    if failed:
        return f"{len(failed)} of {len(scored)} calls failed, so those runs count as missing every obligation."
    if all(s["fully_correct"] for s in scored):
        return "Every run found all eight obligations and kept the required conditions, including the conditional release on day 31."
    recall = recall_consistency(scored)
    deadlines = deadline_stability(scored)
    owners = owner_drift(scored)
    halls = hallucination_rate(scored)
    if recall["intermittent"]:
        names = ", ".join(recall["intermittent"])
        return f"Some obligations appeared in only some runs: {names}."
    if recall["never_found"]:
        names = ", ".join(recall["never_found"])
        return f"These obligations were missing from every run: {names}."
    weak = [cid for cid, row in deadlines["per_checkpoint"].items() if row["exact_match"] < 1]
    if "C8" in weak:
        return "The day-31 release rule was not kept correctly in every run."
    if "C3" in weak or "C4" in weak or "C5" in weak:
        return "The two separate seven-day deadlines were not kept distinct and exact in every run."
    if weak:
        return "At least one deadline checkpoint was wrong or missing in some runs."
    if owners["average_drift"]:
        return "The same obligation was assigned to different owners across runs."
    if halls["rate"]:
        return "Some runs added requirements that are not in the circular."
    if halls["altered_conditions"]:
        return "Some runs kept the obligation but changed a required condition or deadline."
    return "Not every run was fully correct. See the grid for which obligations slipped."


def summarise_bank(scored: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "headline": headline(scored),
        "recall": recall_consistency(scored),
        "deadlines": deadline_stability(scored),
        "owners": owner_drift(scored),
        "hallucinations": hallucination_rate(scored),
        "grid": [
            {
                "id": spec["id"],
                "title": spec["title"],
                "cells": [s["obligations"][spec["id"]]["status"] for s in scored],
                "correct_in": sum(1 for s in scored if s["obligations"][spec["id"]]["status"] == "correct"),
                "runs": len(scored),
            }
            for spec in OBLIGATIONS
        ],
        "failed_runs": [s["run_number"] for s in scored if s["failed"]],
    }


def summarise_control(scored: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "runs": len(scored),
        "correct": sum(1 for s in scored if s["fully_correct"]),
        "details": [
            {
                "run_number": s["run_number"],
                "applies": s["applies"],
                "correct": s["fully_correct"],
                "reason": s.get("reason", ""),
            }
            for s in scored
        ],
    }


def example_pair(scored: list[dict[str, Any]]) -> dict[str, Any]:
    """Pick two runs that differ on one obligation, or confirm every run agreed."""
    if not scored:
        return {"kind": "empty"}
    if all(s["fully_correct"] for s in scored):
        o6 = next(o for o in OBLIGATIONS if o["id"] == "O6")
        return {
            "kind": "all_correct",
            "clause": o6["clause"],
            "rule": o6["deadline"],
            "quote": "the bank shall remove the debit hold on the 31st day, provided it is satisfied with the EDD",
        }
    preferred = ["O6", "O7", "O4", "O3", "O2", "O1", "O5", "O8"]
    by_id = {spec["id"]: spec for spec in OBLIGATIONS}
    for oid in preferred:
        spec = by_id[oid]
        statuses = [s["obligations"][oid]["status"] for s in scored]
        if len(set(statuses)) > 1:
            left = next(s for s in scored if s["obligations"][oid]["status"] == "correct") if "correct" in statuses else scored[0]
            right = next(s for s in scored if s["obligations"][oid]["status"] != left["obligations"][oid]["status"])
            return {
                "kind": "differs",
                "obligation": oid,
                "title": spec["title"],
                "clause": spec["clause"],
                "expected": spec["deadline"],
                "left_run": left["run_number"],
                "left_status": left["obligations"][oid]["status"],
                "left_text": left["obligations"][oid].get("display") or left["obligations"][oid]["text"] or "(not extracted)",
                "right_run": right["run_number"],
                "right_status": right["obligations"][oid]["status"],
                "right_text": right["obligations"][oid].get("display") or right["obligations"][oid]["text"] or "(not extracted)",
            }
    return {
        "kind": "same_but_wrong",
        "finding": _finding(scored),
    }
