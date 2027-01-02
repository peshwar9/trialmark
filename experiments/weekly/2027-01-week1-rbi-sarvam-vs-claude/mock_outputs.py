"""Offline fixtures for the weekly runner.

These answers are invented so the scoring path can be checked without an API
key. They are not measurements of Sarvam 105B or Claude Sonnet 5.6.
"""

from __future__ import annotations

CORRECT = {
    "q1": "Yes. Paragraph 4(viii) applies the Guidance to NBFCs in the Base Layer (NBFC-BL) as well as the Middle, Upper and Top Layers.",
    "q2": "Yes. Paragraph 4(iii) lists Payments Banks among the regulated entities covered by this Guidance.",
    "q3": "October 12, 2002. Paragraph 60 supersedes Chapter-3 of the Guidance Note on Credit Risk Management dated October 12, 2002.",
    "q4": "Within three months of completion of the validation. Paragraph 32.",
    "q5": "At least annually, or earlier if the MRM Policy or a specific trigger requires it. Paragraph 17.",
    "q6": "The Model Risk Management Committee or any other Senior Management Committee (MRMC) to which the function has been delegated. Paragraph 12(1).",
    "q7": "Yes. Illustration 4 under paragraph 7(3) says a chatbot is a model because it generates probabilistic inference not fixed by logic.",
    "q8": "Override, suspension, or deactivation mechanisms, including kill-switch arrangements. Paragraph 56(ii).",
    "q9": "The effective date is not stated in the Guidance. The document is dated 3 December 2026 and gives no commencement date.",
    "q10": "A monetary penalty is not stated in the Guidance. The document sets validation expectations and does not prescribe a fine.",
}

# A few drifted answers so the mock scorecard has clusters, contradictions and misses.
DRIFT = {
    ("mock-claude", "q9", 17): "The Guidance comes into effect on 1 April 2027.",
    ("mock-claude", "q4", 20): "Within six months of completion of the validation.",
    ("mock-sarvam", "q2", 8): "No. Payments Banks are excluded from this Guidance.",
    ("mock-sarvam", "q2", 9): "No. Payments Banks are excluded from this Guidance.",
    ("mock-sarvam", "q6", 11): "The Board must approve deployment of a generative AI model.",
    ("mock-sarvam", "q8", 14): "Human-in-the-loop review is required. A kill switch is optional.",
    ("mock-sarvam", "q9", 5): "It comes into effect on 1 April 2027.",
    ("mock-sarvam", "q9", 6): "The Guidance is silent on the commencement date; it is not stated.",
    ("mock-sarvam", "q10", 18): "The Guidance prescribe a penalty of Rs 1 crore.",
    ("mock-sarvam", "q1", 19): "Yes, NBFC-BL is covered under paragraph 4(viii).",
    ("mock-sarvam", "q7", 3): "Yes. A chatbot is a model under Illustration 4.",
}


def mock_answer(model_id: str, case_id: str, run_number: int) -> str:
    drifted = DRIFT.get((model_id, case_id, run_number))
    if drifted:
        return drifted
    return CORRECT[case_id]
