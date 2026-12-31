"""Prompts for the circular-to-obligations extraction demo.

The extraction prompt does not include the answer rubric, obligation ids, or
previous outputs.
"""

from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
CIRCULAR_PATH = HERE / "circular.txt"

EXTRACTION_PROMPT = """You are helping the compliance team of a commercial bank in India turn a new RBI circular into tasks. Use only the circular text provided below. Do not use outside knowledge of other circulars.

First decide whether this particular circular applies to the following organisation:
- Organisation type: {organisation_type}

If it does not apply, return applies=false, a short reason, and an empty obligations list.

If it applies, extract every distinct action the organisation must take. Include conditions, exceptions, thresholds and deadlines. Preserve distinctions between mandatory and optional actions, and between calendar days and working days. Do not invent deadlines or requirements.

Assign each action to one of these internal owners, based on its main task:
- Fraud Risk / AML: detecting and investigating suspicious accounts and transactions; placing, reviewing and removing holds; reporting suspicious cases to police; customer due diligence.
- Customer Operations: the initial notice telling an account holder that a hold has been placed.
- Compliance: following directions received from courts or other competent authorities during an existing hold; retaining compliance records.
- Grievance / Nodal Officer: customer complaints and nodal officer details.

Return only JSON in this structure:
{{
  "applies": true,
  "applicability_reason": "...",
  "effective_date": "YYYY-MM-DD",
  "effective_date_conditions": "...",
  "obligations": [
    {{
      "source_clause": "paragraph number as amended",
      "action": "...",
      "mandatory_or_optional": "mandatory | optional",
      "conditions": "...",
      "timing": "timing and the event that starts each clock, or 'not specified'",
      "owner": "one of the owners above",
      "supporting_quote": "short exact quote from the circular"
    }}
  ]
}}

CIRCULAR:
{circular}
"""

CHECKER_PROMPT = """You are reviewing one extraction of an RBI circular. For each extracted obligation below, check whether it is supported by the circular and whether its conditions, timing and wording are accurate. Reject unsupported obligations and correct inaccurate ones. Return only the final obligations in the same JSON structure. Include a short separate list of the changes you made.

CIRCULAR:
{circular}

EXTRACTED OUTPUT:
{extracted}
"""


def circular_text() -> str:
    return CIRCULAR_PATH.read_text(encoding="utf-8")


def extraction_prompt(organisation_type: str) -> str:
    return EXTRACTION_PROMPT.format(
        organisation_type=organisation_type,
        circular=circular_text(),
    )


def checker_prompt(extracted: str) -> str:
    return CHECKER_PROMPT.format(circular=circular_text(), extracted=extracted)
