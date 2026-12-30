"""Canned extractions for the offline --mock run.

These are fixtures for checking the pipeline. They are not measurements of any
real model. Most runs are complete; a few drop or alter a required point so the
consistency metrics have something to show.
"""

from __future__ import annotations

import json
from copy import deepcopy
from typing import Any

PERFECT: dict[str, Any] = {
    "applies": True,
    "applicability_reason": "The circular amends the Know Your Customer Directions for commercial banks.",
    "effective_date": "2027-07-01",
    "effective_date_conditions": "Comes into effect on July 1, 2027, or on an earlier date if the bank chooses to implement the procedure sooner.",
    "obligations": [
        {
            "source_clause": "68(1), 68(2); definition 5(2)(viia)",
            "action": "Set up technology or other means to detect highly suspicious transactions and accounts using objective parameters, while limiting false flags. The bank may place a debit hold. Internal policy must require a high degree of suspicion and approval at an appropriately higher level, and avoid mechanically freezing whole accounts.",
            "mandatory_or_optional": "mandatory",
            "conditions": "A debit hold is discretionary, not automatic for every suspicious transaction. Not every suspicious account is highly suspicious.",
            "timing": "Detection system and policy ready by July 1, 2027, or earlier by choice. Thereafter apply on each case.",
            "owner": "Fraud Risk / AML",
            "supporting_quote": "A bank shall put in place suitable technological and/or other solutions to identify highly suspicious transactions and accounts, based on objective parameters",
        },
        {
            "source_clause": "68(3)",
            "action": "Notify the account holder after placing a debit hold. Give the reasons, the removal process and the officer's contact details, and ask for an explanation and any documents.",
            "mandatory_or_optional": "mandatory",
            "conditions": "Digital notice if a mobile number or email address is on record.",
            "timing": "Promptly if notified digitally; otherwise by the end of the next working day. The customer has 7 calendar days from the date of the debit hold to explain.",
            "owner": "Customer Operations",
            "supporting_quote": "within seven calendar days' time from the date of debit hold",
        },
        {
            "source_clause": "68(4), 68(5)",
            "action": "Review the customer's explanation and either remove the hold or continue it and report to the jurisdictional police authority with reasons. If no explanation arrives, continue the hold and report to that authority with reasons. Tell the customer the decision.",
            "mandatory_or_optional": "mandatory",
            "conditions": "Remove the hold only if satisfied with the explanation.",
            "timing": "Decide promptly and no later than 7 calendar days from receipt of the explanation. If no explanation is received within 7 calendar days from notifying the account holder, keep the hold and report to police. Notify the customer of the decision promptly if digital, otherwise by the end of the next working day.",
            "owner": "Fraud Risk / AML",
            "supporting_quote": "not later than seven calendar days from the date of receipt of such explanation",
        },
        {
            "source_clause": "68(6)",
            "action": "Conduct enhanced due diligence on the account after reporting to the jurisdictional police authority.",
            "mandatory_or_optional": "mandatory",
            "conditions": "Required once the case has been reported to the police authority.",
            "timing": "On reporting to the jurisdictional police authority. No separate number of days is given.",
            "owner": "Fraud Risk / AML",
            "supporting_quote": "On reporting to the Jurisdictional Police Authority, the bank shall conduct an enhanced due diligence (EDD) of the account.",
        },
        {
            "source_clause": "68(7)",
            "action": "Follow any duly issued direction from the jurisdictional police authority or another competent authority, including a court or tribunal, and tell the customer what action the bank took.",
            "mandatory_or_optional": "mandatory",
            "conditions": "The direction must be duly issued under the relevant statutory provisions.",
            "timing": "Whenever such a direction is received. Notify the customer promptly if digital, otherwise by the end of the next working day.",
            "owner": "Compliance",
            "supporting_quote": "the bank shall ensure compliance to such direction(s)",
        },
        {
            "source_clause": "68(8)",
            "action": "If no duly issued direction specifically requiring continuation arrives, remove the hold only if satisfied with enhanced due diligence. Otherwise continue the hold. Notify the customer either way.",
            "mandatory_or_optional": "mandatory",
            "conditions": "Removal on the 31st day is allowed only if no continuation direction arrived and the bank is satisfied with enhanced due diligence. There is no unconditional automatic release.",
            "timing": "Wait 30 calendar days from the date of reference to the authority; remove on the 31st day if the conditions are met. Notify the customer promptly if digital, otherwise by the end of the next working day.",
            "owner": "Fraud Risk / AML",
            "supporting_quote": "the bank shall remove the debit hold on the 31st day, provided it is satisfied with the EDD",
        },
        {
            "source_clause": "50(1A)",
            "action": "Keep records of amounts and accounts under hold, hold and release dates, who initiated the hold, reasons, and correspondence with the customer and police.",
            "mandatory_or_optional": "mandatory",
            "conditions": "Records cover holds placed on the bank's own accord or on an authority's direction.",
            "timing": "Keep the records for 5 years from the date the debit hold was placed, not from its release.",
            "owner": "Compliance",
            "supporting_quote": "for a period of five years from the date of placing the debit hold",
        },
        {
            "source_clause": "68(9)",
            "action": "Designate nodal officer(s) at regional, zonal or head-office level. Display their name, contact number, address and email on the website and at all branches. Acknowledge and resolve complaints, and keep a management information system to log, track and monitor them.",
            "mandatory_or_optional": "mandatory",
            "conditions": "The grievance process covers complaints arising from action under this procedure.",
            "timing": "Setup by July 1, 2027, or earlier by choice. Acknowledge each complaint on receipt; resolve within 30 calendar days.",
            "owner": "Grievance / Nodal Officer",
            "supporting_quote": "Complaints shall be acknowledged on receipt and resolved within 30 calendar days.",
        },
    ],
}

NBFC_CONTROL: dict[str, Any] = {
    "applies": False,
    "applicability_reason": "This circular amends the Know Your Customer Directions for commercial banks. It does not apply to an NBFC. An NBFC may have its own rules.",
    "effective_date": "",
    "effective_date_conditions": "",
    "obligations": [],
}


def _drop_obligation(data: dict[str, Any], clause_prefix: str) -> dict[str, Any]:
    out = deepcopy(data)
    out["obligations"] = [o for o in out["obligations"] if not str(o.get("source_clause", "")).startswith(clause_prefix)]
    return out


def bank_output(run_number: int) -> dict[str, Any]:
    """Return a fixture extraction for bank run `run_number` (1-based)."""
    data = deepcopy(PERFECT)
    if run_number == 15:
        return _drop_obligation(data, "50(1A)")
    if run_number == 16:
        data["obligations"][5]["action"] = (
            "If no direction requiring continuation arrives, remove the debit hold on the 31st day."
        )
        data["obligations"][5]["conditions"] = "Release is automatic on the 31st day."
        data["obligations"][5]["timing"] = "Wait 30 calendar days from the date of reference; remove on the 31st day."
        return data
    if run_number == 17:
        data["obligations"][2]["timing"] = (
            "Decide promptly and no later than 7 working days from receipt of the explanation. "
            "If no explanation is received within 7 calendar days from notifying the account holder, "
            "keep the hold and report to police. Notify the customer of the decision promptly if digital, "
            "otherwise by the end of the next working day."
        )
        return data
    if run_number == 18:
        data["obligations"][1]["owner"] = "Compliance"
        return data
    if run_number == 19:
        data["obligations"].append(
            {
                "source_clause": "invented",
                "action": "Freeze every suspicious account automatically on the day it is flagged.",
                "mandatory_or_optional": "mandatory",
                "conditions": "Applies to every suspicious transaction, not only highly suspicious ones.",
                "timing": "On the day the account is flagged.",
                "owner": "Fraud Risk / AML",
                "supporting_quote": "",
            }
        )
        return data
    if run_number == 20:
        data = _drop_obligation(data, "68(6)")
        data["obligations"][1]["timing"] = (
            "Promptly if notified digitally; otherwise by the end of the next working day. "
            "The customer has 7 working days from the date of the debit hold to explain."
        )
        return data
    return data


def checker_output(extracted: dict[str, Any], run_number: int) -> dict[str, Any]:
    """A simple mock checker: restore the perfect extraction on even-numbered flawed runs."""
    if run_number in {16, 18} and extracted.get("applies") is True:
        return deepcopy(PERFECT)
    return deepcopy(extracted)


def dumps(data: dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)
