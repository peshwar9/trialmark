"""Model adapters for the weekly consistency run.

Claude uses Trialmark's built-in Anthropic runner. Sarvam uses the official
OpenAI-compatible Chat Completions V2 endpoint. The mock runner returns local
fixtures and spends nothing.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from trialmark import RunOutput
from trialmark.plugins import make_runner
from trialmark.record import ModelEntry
from trialmark.testset import Case

from mock_outputs import mock_answer
from prompts import SYSTEM_PROMPT

SARVAM_URL = "https://api.sarvam.ai/v2/chat/completions"
# Introductory Sarvam 105B prices, ₹ per million tokens, from docs.sarvam.ai
# on 2 January 2027. Converted with the rate recorded in the run settings.
SARVAM_PRICING_INR = {"input": 10.0, "cached_input": 0.25, "output": 25.0}
CLAUDE_PRICING_USD = {"input": 2.0, "output": 10.0, "cache_read": 0.10, "cache_write": 2.50}


def _text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


class MockRunner:
    """Offline stand-in. costs_money is False, so Trialmark needs no --yes."""

    costs_money = False

    def __init__(self) -> None:
        self._counts: dict[tuple[str, str], int] = {}

    def estimate_cost(self, model: ModelEntry, case: Case) -> float | None:
        return 0.0

    def run(self, model: ModelEntry, case: Case) -> RunOutput:
        key = (model.id, case.id)
        n = self._counts.get(key, 0) + 1
        self._counts[key] = n
        answer = mock_answer(model.id, case.id, n)
        return RunOutput(output=answer, cost_usd=0.0, latency_ms=5 + (n % 7), input_tokens=0, output_tokens=0)


class AnthropicAdapter:
    """Calls Claude through Trialmark's anthropic runner. Does not send temperature."""

    costs_money = True

    def __init__(self) -> None:
        self._inner = None

    def prepare(self) -> None:
        self._inner = make_runner("anthropic")
        prepare = getattr(self._inner, "prepare", None)
        if callable(prepare):
            prepare()

    def estimate_cost(self, model: ModelEntry, case: Case) -> float | None:
        if self._inner is None:
            self._inner = make_runner("anthropic")
        estimate = getattr(self._inner, "estimate_cost", None)
        if callable(estimate):
            return estimate(model, case)
        return None

    def run(self, model: ModelEntry, case: Case) -> RunOutput:
        assert self._inner is not None
        settings = dict(model.settings)
        settings["system"] = SYSTEM_PROMPT
        settings.setdefault("pricing", CLAUDE_PRICING_USD)
        # Claude Sonnet 5.6 rejects temperature, top_p and top_k.
        extra = dict(settings.get("extra") or {})
        extra.pop("temperature", None)
        extra.pop("top_p", None)
        extra.pop("top_k", None)
        settings["extra"] = extra
        live = ModelEntry(id=model.id, provider="anthropic", settings=settings, runner="anthropic")
        return self._inner.run(live, case)


class SarvamAdapter:
    """Calls Sarvam 105B on POST https://api.sarvam.ai/v2/chat/completions.

    Reads SARVAM_API_KEY. Sends api-subscription-key, which Sarvam documents
    for every endpoint.
    """

    costs_money = True

    def __init__(self, api_key: str | None = None, timeout: int = 120) -> None:
        self.api_key = api_key
        self.timeout = timeout

    def prepare(self) -> None:
        key = self.api_key or os.environ.get("SARVAM_API_KEY")
        if not key:
            raise ValueError("The Sarvam runner found no credentials. Set SARVAM_API_KEY.")
        self.api_key = key

    def estimate_cost(self, model: ModelEntry, case: Case) -> float | None:
        s = model.settings
        inr_per_usd = float(s.get("inr_per_usd") or 93.67)
        prompt_tokens = (len(SYSTEM_PROMPT) + len(_text(case.input))) / 4
        out_tokens = float(s.get("expected_output_tokens", 400))
        inr = (
            prompt_tokens * SARVAM_PRICING_INR["input"]
            + out_tokens * SARVAM_PRICING_INR["output"]
        ) / 1e6
        return inr / inr_per_usd

    def run(self, model: ModelEntry, case: Case) -> RunOutput:
        self.prepare()
        s = model.settings
        payload: dict[str, Any] = {
            "model": model.id,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": _text(case.input)},
            ],
            "max_tokens": int(s.get("max_tokens", 4096)),
            "temperature": float(s.get("temperature", 1.0)),
        }
        if "reasoning_effort" in s:
            payload["reasoning_effort"] = s["reasoning_effort"]
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            SARVAM_URL,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "api-subscription-key": self.api_key or "",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"Sarvam HTTP {e.code}: {detail}") from None
        choice = (raw.get("choices") or [{}])[0]
        message = choice.get("message") or {}
        text = message.get("content") or ""
        if isinstance(text, list):
            text = "".join(
                part.get("text", "") if isinstance(part, dict) else str(part) for part in text
            )
        usage = raw.get("usage") or {}
        input_tokens = int(usage.get("prompt_tokens") or usage.get("input_tokens") or 0)
        output_tokens = int(usage.get("completion_tokens") or usage.get("output_tokens") or 0)
        cached = int(
            (usage.get("prompt_tokens_details") or {}).get("cached_tokens")
            or usage.get("cached_tokens")
            or 0
        )
        inr_per_usd = float(s.get("inr_per_usd") or 93.67)
        billable_in = max(0, input_tokens - cached)
        cost_inr = (
            billable_in * SARVAM_PRICING_INR["input"]
            + cached * SARVAM_PRICING_INR["cached_input"]
            + output_tokens * SARVAM_PRICING_INR["output"]
        ) / 1e6
        error = None
        finish = choice.get("finish_reason")
        if finish == "length":
            error = "The answer was cut off at max_tokens."
        elif not str(text).strip():
            error = "The model returned an empty answer."
        note = ""
        if message.get("reasoning") or message.get("reasoning_content"):
            note = "Sarvam returned a reasoning trace; the scored answer is the visible content."
        return RunOutput(
            output=str(text),
            cost_usd=cost_inr / inr_per_usd,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            error=error,
            note=note,
        )
