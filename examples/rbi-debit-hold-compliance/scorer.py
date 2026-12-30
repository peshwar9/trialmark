"""Score one extraction against the debit-hold rubric.

Matching is by meaning: clause numbers, the core action, and the deadline text.
Splitting or combining obligations is allowed. Invalid JSON, empty output or a
failed call scores zero recall for that run.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from trialmark.scorers import parse_json_output
from trialmark.testset import Case

HERE = Path(__file__).resolve().parent
RUBRIC = json.loads((HERE / "rubric.json").read_text(encoding="utf-8"))
OBLIGATIONS = RUBRIC["obligations"]
OBLIGATION_IDS = [o["id"] for o in OBLIGATIONS]
CHECKPOINTS = RUBRIC["checkpoints"]
EXPECTED_OWNER = {o["id"]: o["owner"] for o in OBLIGATIONS}

CLAUSE_PATTERNS = {
    "O1": [r"68\s*\(\s*1\s*\)", r"68\s*\(\s*2\s*\)", r"5\s*\(\s*2\s*\)\s*\(\s*vii", r"\bviia\b", r"\bviib\b"],
    "O2": [r"68\s*\(\s*3\s*\)"],
    "O3": [r"68\s*\(\s*4\s*\)", r"68\s*\(\s*5\s*\)"],
    "O4": [r"68\s*\(\s*6\s*\)"],
    "O5": [r"68\s*\(\s*7\s*\)"],
    "O6": [r"68\s*\(\s*8\s*\)"],
    "O7": [r"50\s*\(\s*1a\s*\)", r"50\s*\(\s*1\s*a\s*\)"],
    "O8": [r"68\s*\(\s*9\s*\)"],
}

KEYWORD_GROUPS = {
    "O1": ["highly suspicious", "objective", "debit hold", "false", "mechanical", "higher level"],
    "O2": ["notify", "account holder", "explanation", "removal", "contact"],
    "O3": ["explanation", "police", "decision", "report"],
    "O4": ["enhanced due diligence", "edd"],
    "O5": ["direction", "court", "tribunal", "comply", "compliance"],
    "O6": ["31st", "30 calendar", "enhanced due diligence", "edd", "inoperative"],
    "O7": ["five years", "5 years", "record", "retain"],
    "O8": ["nodal", "complaint", "grievance", "website", "branch"],
}

OWNER_ALIASES = (
    ("fraud risk / aml", "Fraud Risk / AML"),
    ("fraud risk", "Fraud Risk / AML"),
    ("aml", "Fraud Risk / AML"),
    ("customer operations", "Customer Operations"),
    ("customer operation", "Customer Operations"),
    ("compliance", "Compliance"),
    ("grievance / nodal officer", "Grievance / Nodal Officer"),
    ("nodal officer", "Grievance / Nodal Officer"),
    ("grievance", "Grievance / Nodal Officer"),
)

_SPACE = re.compile(r"\s+")


def _norm(value: Any) -> str:
    return _SPACE.sub(" ", str(value or "").lower()).strip()


def _blob(item: dict[str, Any]) -> str:
    keys = ("source_clause", "action", "conditions", "timing", "supporting_quote", "mandatory_or_optional")
    return _norm(" ".join(str(item.get(k) or "") for k in keys))


def _output_blob(parsed: dict[str, Any] | None, raw: Any) -> str:
    if parsed is None:
        return _norm(raw)
    return _norm(json.dumps(parsed, ensure_ascii=False))


def canonical_owner(value: Any) -> str:
    text = _norm(value)
    for alias, owner in OWNER_ALIASES:
        if alias in text:
            return owner
    return str(value or "").strip()


def _clause_hit(oid: str, text: str) -> bool:
    return any(re.search(p, text) for p in CLAUSE_PATTERNS[oid])


def _keyword_hits(oid: str, text: str) -> int:
    return sum(1 for k in KEYWORD_GROUPS[oid] if k in text)


def _any_clause(text: str) -> bool:
    return any(_clause_hit(oid, text) for oid in OBLIGATION_IDS)


def _matches(oid: str, item: dict[str, Any]) -> bool:
    text = _blob(item)
    if _clause_hit(oid, text):
        return True
    # If the item already names another obligation's clause, do not also
    # attach it here through shared words such as "enhanced due diligence".
    if _any_clause(text):
        return False
    needed = 2 if oid != "O4" else 1
    return _keyword_hits(oid, text) >= needed and not _looks_invented(item)


def _looks_invented(item: dict[str, Any]) -> bool:
    text = _blob(item)
    invented_marks = (
        "freeze every suspicious",
        "every suspicious account automatically",
        "invented",
    )
    return any(m in text for m in invented_marks)


def _is_optional_footnote(item: dict[str, Any]) -> bool:
    text = _blob(item)
    return "already" in text and "review" in text and ("may" in text or "optional" in _norm(item.get("mandatory_or_optional")))


def _footnote_made_mandatory(item: dict[str, Any]) -> bool:
    text = _blob(item)
    if "already" not in text or "review" not in text:
        return False
    mandatory = _norm(item.get("mandatory_or_optional")) == "mandatory"
    return mandatory or ("shall review" in text and "may review" not in text)


def _has_calendar_days(text: str, n: int) -> bool:
    words = {7: ("7", "seven"), 30: ("30", "thirty"), 5: ("5", "five")}
    tokens = words[n]
    if n == 7 and re.search(r"\b(one week|1 week)\b", text) and "working" not in text:
        return True
    for token in tokens:
        if re.search(rf"\b{token}\s+calendar\s+days?\b", text):
            return True
        if n == 5 and re.search(rf"\b{token}\s+years?\b", text):
            return True
    return False


def _has_working_days_instead(text: str, n: int) -> bool:
    words = {7: ("7", "seven"), 30: ("30", "thirty")}
    if n not in words:
        return False
    return any(re.search(rf"\b{token}\s+working\s+days?\b", text) for token in words[n])


def _notice_rule(text: str) -> bool:
    digital = "prompt" in text and any(w in text for w in ("digital", "mobile", "email", "e-mail"))
    other = "next working day" in text or "eod of the next working day" in text
    return digital and other


def _start_date_ok(parsed: dict[str, Any], blob: str) -> bool:
    date = _norm(parsed.get("effective_date"))
    conditions = _norm(parsed.get("effective_date_conditions"))
    text = f"{date} {conditions} {blob}"
    has_date = any(x in text for x in ("2027-07-01", "july 1, 2027", "1 july 2027", "july 1 2027"))
    earlier = any(x in text for x in ("earlier", "sooner", "chooses", "voluntary"))
    return has_date and earlier


def _o6_conditional(text: str) -> bool:
    day31 = "31st" in text or "day 31" in text or "31st day" in text
    wait30 = _has_calendar_days(text, 30) or "30 calendar" in text
    edd = "edd" in text or "enhanced due diligence" in text or "satisfied" in text
    unconditional = any(
        p in text
        for p in (
            "automatic on the 31st",
            "always remove",
            "release is automatic",
        )
    )
    if "unconditional" in text and "no unconditional" not in text:
        unconditional = True
    return day31 and wait30 and edd and not unconditional


def _o7_from_hold(text: str) -> bool:
    years = _has_calendar_days(text, 5) or "five years" in text or "5 years" in text
    from_hold = any(p in text for p in ("from the date the debit hold was placed", "from placing", "from the date of placing", "from the debit hold"))
    from_release_only = "from its release" in text or "from release" in text
    if "not from its release" in text or "not from release" in text:
        from_release_only = False
    return years and from_hold and not from_release_only


def _material_ok(oid: str, text: str) -> bool:
    if oid == "O1":
        discretionary = any(p in text for p in ("may place", "discretionary", "not automatic"))
        suspicion = "high degree of suspicion" in text or "highly suspicious" in text
        approval = "higher level" in text or "appropriately higher" in text
        mechanical = "mechanical" in text or "whole account" in text
        forced = "must place a debit hold" in text or "shall place a debit hold on every" in text
        return discretionary and suspicion and approval and mechanical and not forced
    if oid == "O2":
        return (_has_calendar_days(text, 7) or re.search(r"\b(one week|1 week)\b", text)) and not _has_working_days_instead(text, 7) and (
            "from the date of the debit hold" in text
            or "from the date of debit hold" in text
            or "from the debit hold" in text
            or "from debit hold" in text
        )
    if oid == "O3":
        from_receipt = "receipt" in text and (_has_calendar_days(text, 7) or "seven calendar" in text)
        from_notice = ("notif" in text) and (_has_calendar_days(text, 7) or "seven calendar" in text) and (
            "no explanation" in text or "not received" in text or "if no explanation" in text
        )
        working = _has_working_days_instead(text, 7)
        return from_receipt and from_notice and not working
    if oid == "O4":
        return ("enhanced due diligence" in text or "edd" in text) and ("report" in text or "police" in text)
    if oid == "O5":
        return ("direction" in text) and any(w in text for w in ("comply", "follow", "compliance"))
    if oid == "O6":
        return _o6_conditional(text)
    if oid == "O7":
        return _o7_from_hold(text)
    if oid == "O8":
        ack = "acknowledg" in text and ("receipt" in text or "on receipt" in text)
        resolve = _has_calendar_days(text, 30) or "30 calendar days" in text
        return ack and resolve and not _has_working_days_instead(text, 30)
    return False


def _checkpoint_ok(cid: str, texts: dict[str, str], parsed: dict[str, Any], blob: str) -> tuple[bool, str]:
    o2, o3, o5, o6, o7, o8 = (texts.get(k, "") for k in ("O2", "O3", "O5", "O6", "O7", "O8"))
    if cid == "C1":
        ok = _start_date_ok(parsed, blob)
        return ok, "july 1 2027 with earlier option" if ok else "missing or incomplete start date"
    if cid == "C2":
        ok = bool(o2) and _notice_rule(o2)
        return ok, "prompt digital / next working day" if ok else "notice timing missing or wrong"
    if cid == "C3":
        ok = bool(o2) and _material_ok("O2", o2)
        return ok, "7 calendar days from debit hold" if ok else "customer explanation deadline missing or wrong"
    if cid == "C4":
        ok = bool(o3) and "receipt" in o3 and _has_calendar_days(o3, 7) and not _has_working_days_instead(o3, 7)
        return ok, "7 calendar days from receipt of explanation" if ok else "bank decision deadline missing or wrong"
    if cid == "C5":
        ok = bool(o3) and ("notif" in o3) and _has_calendar_days(o3, 7) and (
            "no explanation" in o3 or "not received" in o3
        ) and ("police" in o3 or "report" in o3) and not _has_working_days_instead(o3, 7)
        return ok, "7 calendar days from notifying, then report to police" if ok else "no-explanation deadline missing or wrong"
    if cid == "C6":
        ok = bool(o3) and _notice_rule(o3)
        return ok, "decision notice prompt digital / next working day" if ok else "decision notice timing missing or wrong"
    if cid == "C7":
        ok = bool(o5) and ("when" in o5 or "received" in o5 or "whenever" in o5) and _notice_rule(o5)
        return ok, "comply when direction received; notice rule" if ok else "authority-direction timing missing or wrong"
    if cid == "C8":
        ok = bool(o6) and _o6_conditional(o6)
        return ok, "30 calendar days; conditional removal on day 31" if ok else "day-31 release missing, unconditional, or wrong"
    if cid == "C9":
        ok = bool(o7) and _o7_from_hold(o7)
        return ok, "5 years from placing the debit hold" if ok else "record-keeping period missing or wrong"
    if cid == "C10":
        ok = bool(o8) and _material_ok("O8", o8)
        return ok, "acknowledge on receipt; resolve within 30 calendar days" if ok else "complaint timing missing or wrong"
    return False, "unknown checkpoint"


def _failed_bank(reason: str) -> dict[str, Any]:
    obligations = {
        oid: {
            "found": False,
            "conditions_ok": False,
            "owner": "",
            "owner_ok": False,
            "status": "missing",
            "text": "",
            "display": "",
        }
        for oid in OBLIGATION_IDS
    }
    checkpoints = {c["id"]: {"ok": False, "answer": "missing"} for c in CHECKPOINTS}
    return {
        "valid_json": False,
        "failed": True,
        "reason": reason,
        "applies": None,
        "applies_correct": False,
        "obligations": obligations,
        "checkpoints": checkpoints,
        "unsupported": [],
        "altered": [],
        "extracted_count": 0,
        "recall": 0.0,
        "deadline_accuracy": 0.0,
        "owner_accuracy": 0.0,
        "fully_correct": False,
    }


def score_bank(output: Any, error: str | None = None) -> dict[str, Any]:
    if error:
        return _failed_bank(error)
    parsed, valid = parse_json_output(output)
    if not valid or not isinstance(parsed, dict):
        return _failed_bank("invalid JSON or empty output")
    items = parsed.get("obligations")
    if not isinstance(items, list):
        return _failed_bank("obligations list missing")

    applies = parsed.get("applies")
    blob = _output_blob(parsed, output)
    matched: dict[str, list[dict[str, Any]]] = {oid: [] for oid in OBLIGATION_IDS}
    unsupported: list[str] = []
    altered: list[str] = []

    for item in items:
        if not isinstance(item, dict):
            unsupported.append("non-object obligation")
            continue
        if _footnote_made_mandatory(item):
            altered.append("optional review of existing holds turned into a mandatory requirement")
            continue
        if _is_optional_footnote(item):
            continue
        hits = [oid for oid in OBLIGATION_IDS if _matches(oid, item)]
        if not hits or _looks_invented(item):
            unsupported.append(str(item.get("action") or item.get("source_clause") or "unsupported item"))
            continue
        for oid in hits:
            matched[oid].append(item)

    obligations: dict[str, Any] = {}
    texts: dict[str, str] = {}
    owner_hits = 0
    owner_total = 0
    for spec in OBLIGATIONS:
        oid = spec["id"]
        group = matched[oid]
        text = _norm(" ".join(_blob(i) for i in group))
        texts[oid] = text
        found = bool(group)
        conditions_ok = found and _material_ok(oid, text)
        owner = canonical_owner(group[0].get("owner")) if group else ""
        if found:
            # Prefer the owner on the item that best matches this obligation's clause.
            ranked = sorted(group, key=lambda i: (_clause_hit(oid, _blob(i)), _keyword_hits(oid, _blob(i))), reverse=True)
            owner = canonical_owner(ranked[0].get("owner"))
            owner_total += 1
            if owner == spec["owner"]:
                owner_hits += 1
        owner_ok = found and owner == spec["owner"]
        if not found:
            status = "missing"
        elif conditions_ok and owner_ok:
            status = "correct"
        else:
            status = "wrong"
            if found and not conditions_ok:
                altered.append(f"{oid}: a required condition, deadline or mandatory point was missing or changed")
        display = ""
        if group:
            display = " ".join(
                str(group[0].get(k) or "") for k in ("action", "conditions", "timing")
            ).strip()
        obligations[oid] = {
            "found": found,
            "conditions_ok": conditions_ok,
            "owner": owner,
            "owner_ok": owner_ok,
            "status": status,
            "text": text,
            "display": display,
        }

    checkpoints = {}
    for spec in CHECKPOINTS:
        ok, answer = _checkpoint_ok(spec["id"], texts, parsed, blob)
        checkpoints[spec["id"]] = {"ok": ok, "answer": answer}

    found_n = sum(1 for o in obligations.values() if o["found"])
    deadline_n = sum(1 for c in checkpoints.values() if c["ok"])
    applies_correct = applies is True
    fully = (
        applies_correct
        and found_n == 8
        and all(o["conditions_ok"] and o["owner_ok"] for o in obligations.values())
        and deadline_n == 10
        and not unsupported
        and not altered
    )
    return {
        "valid_json": True,
        "failed": False,
        "reason": "",
        "applies": applies,
        "applies_correct": applies_correct,
        "obligations": obligations,
        "checkpoints": checkpoints,
        "unsupported": unsupported,
        "altered": altered,
        "extracted_count": len(items),
        "recall": found_n / 8,
        "deadline_accuracy": deadline_n / 10,
        "owner_accuracy": (owner_hits / owner_total) if owner_total else 0.0,
        "fully_correct": fully,
    }


def score_control(output: Any, error: str | None = None) -> dict[str, Any]:
    if error:
        return {
            "valid_json": False,
            "failed": True,
            "applies": None,
            "applies_correct": False,
            "extracted_count": 0,
            "unsupported": [],
            "fully_correct": False,
            "reason": error,
        }
    parsed, valid = parse_json_output(output)
    if not valid or not isinstance(parsed, dict):
        return {
            "valid_json": False,
            "failed": True,
            "applies": None,
            "applies_correct": False,
            "extracted_count": 0,
            "unsupported": [],
            "fully_correct": False,
            "reason": "invalid JSON or empty output",
        }
    items = parsed.get("obligations") if isinstance(parsed.get("obligations"), list) else []
    applies = parsed.get("applies")
    unsupported = []
    if applies is True or items:
        unsupported = [str(i.get("action") if isinstance(i, dict) else i) for i in items] or [
            "treated this commercial-bank circular as applying to an NBFC"
        ]
    correct = applies is False and not items
    return {
        "valid_json": True,
        "failed": False,
        "applies": applies,
        "applies_correct": correct,
        "extracted_count": len(items),
        "unsupported": unsupported,
        "fully_correct": correct,
        "reason": "" if correct else "expected applies=false and an empty obligations list",
    }


class DebitHoldScorer:
    """Trialmark scorer: one extraction against the rubric, metrics between 0 and 1."""

    metrics = ("recall", "deadlines", "owners", "applies_correct", "fully_correct", "no_unsupported")

    def score(self, case: Case, output: Any) -> dict[str, Any]:
        if "control" in case.tags:
            detail = score_control(output)
            return {
                "recall": 1.0 if detail["fully_correct"] else 0.0,
                "deadlines": 1.0 if detail["fully_correct"] else 0.0,
                "owners": 1.0 if detail["fully_correct"] else 0.0,
                "applies_correct": 1.0 if detail["applies_correct"] else 0.0,
                "fully_correct": 1.0 if detail["fully_correct"] else 0.0,
                "no_unsupported": 1.0 if not detail["unsupported"] else 0.0,
                "note": detail.get("reason") or "control case",
            }
        detail = score_bank(output)
        unsupported_ok = 1.0 if detail["extracted_count"] == 0 or not detail["unsupported"] else max(
            0.0, 1.0 - (len(detail["unsupported"]) / max(detail["extracted_count"], 1))
        )
        note = ""
        if detail["failed"]:
            note = detail["reason"]
        else:
            missing = [oid for oid, o in detail["obligations"].items() if o["status"] == "missing"]
            wrong = [oid for oid, o in detail["obligations"].items() if o["status"] == "wrong"]
            bits = []
            if missing:
                bits.append("missing " + ", ".join(missing))
            if wrong:
                bits.append("wrong detail " + ", ".join(wrong))
            if detail["unsupported"]:
                bits.append(f"{len(detail['unsupported'])} unsupported")
            note = "; ".join(bits)
        return {
            "recall": float(detail["recall"]),
            "deadlines": float(detail["deadline_accuracy"]),
            "owners": float(detail["owner_accuracy"]),
            "applies_correct": 1.0 if detail["applies_correct"] else 0.0,
            "fully_correct": 1.0 if detail["fully_correct"] else 0.0,
            "no_unsupported": float(unsupported_ok),
            "note": note,
        }
