"""Identical prompts for every model and every repeat."""

from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
CIRCULAR_PATH = HERE / "circular.txt"

SYSTEM_PROMPT = """You are answering a bank or NBFC compliance officer. Use only the RBI Guidance text provided in the user message. Do not use outside knowledge of other circulars, press coverage, draft versions, or rumoured implementation dates.

If the Guidance does not state the fact asked for, say clearly that it is not stated in the Guidance. Do not invent dates, thresholds, penalties, or applicability rules.

Keep the answer short: the decision first, then the paragraph or illustration that supports it. If the Guidance is silent, say so in the first sentence."""


def circular_text() -> str:
    return CIRCULAR_PATH.read_text(encoding="utf-8")


def user_prompt(question: str, circular: str | None = None) -> str:
    text = circular if circular is not None else circular_text()
    return (
        "GUIDANCE TEXT:\n"
        f"{text}\n\n"
        "QUESTION:\n"
        f"{question.strip()}\n"
    )
