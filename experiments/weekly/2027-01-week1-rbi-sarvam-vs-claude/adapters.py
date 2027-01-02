"""Model adapters for the weekly consistency run.

Claude uses Trialmark's built-in Anthropic runner. Sarvam uses the official
OpenAI-compatible Chat Completions V2 endpoint. The mock runner returns local
fixtures and spends nothing.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
import urllib.error
import urllib.request
from contextlib import contextmanager
from typing import Any

from trialmark import RunOutput
from trialmark.plugins import make_runner
from trialmark.record import ModelEntry
from trialmark.testset import Case

from mock_outputs import mock_answer
from prompts import SYSTEM_PROMPT, circular_text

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



CLAUDE_CACHE_CONTROL = {"type": "ephemeral"}
CLAUDE_CACHE_PRICING_SOURCE = "https://platform.claude.com/docs/en/build-with-claude/prompt-caching#pricing"


def claude_cost(pricing: dict, usage: dict) -> float:
    return (
        usage["input_tokens"] * float(pricing.get("input", 0))
        + usage["cache_creation_input_tokens"] * float(pricing.get("cache_write", pricing.get("input", 0)))
        + usage["cache_read_input_tokens"] * float(pricing.get("cache_read", pricing.get("input", 0)))
        + usage["output_tokens"] * float(pricing.get("output", 0))
    ) / 1e6


class _CachingClient:
    """Keep the built-in Anthropic runner's behavior while caching a stable prefix."""

    def __init__(self, client: Any, local: threading.local) -> None:
        self._client = client
        self._local = local
        self.messages = self

    @contextmanager
    def stream(self, **params: Any):
        original = params["messages"][0]["content"]
        prefix = "GUIDANCE TEXT:\n" + circular_text() + "\n\n"
        if not isinstance(original, str) or not original.startswith(prefix + "QUESTION:\n"):
            raise ValueError("Cannot cache this prompt: expected the Guidance text followed by one question.")
        question = original[len(prefix):]
        assert prefix + question == original
        params["messages"] = [{
            "role": "user",
            "content": [
                {"type": "text", "text": prefix, "cache_control": dict(CLAUDE_CACHE_CONTROL)},
                {"type": "text", "text": question},
            ],
        }]
        local = self._local

        class Captured:
            def get_final_message(self):
                message = stream.get_final_message()
                u = message.usage
                local.usage = {
                    "input_tokens": int(u.input_tokens or 0),
                    "cache_creation_input_tokens": int(getattr(u, "cache_creation_input_tokens", 0) or 0),
                    "cache_read_input_tokens": int(getattr(u, "cache_read_input_tokens", 0) or 0),
                    "output_tokens": int(u.output_tokens or 0),
                }
                local.response_model = getattr(message, "model", None)
                local.user_prompt_sha256 = hashlib.sha256(original.encode("utf-8")).hexdigest()
                return message

        with self._client.messages.stream(**params) as stream:
            yield Captured()

class AnthropicAdapter:
    """Calls Claude through Trialmark's anthropic runner. Does not send temperature."""

    costs_money = True

    def __init__(self, prompt_cache: bool = False) -> None:
        self._inner = None
        self.prompt_cache = prompt_cache
        self._local = threading.local()
        self._init_lock = threading.Lock()
        self._warm_lock = threading.Lock()
        self._warm = False
        self._cached_runner = None

    def prepare(self) -> None:
        self._inner = make_runner("anthropic")
        prepare = getattr(self._inner, "prepare", None)
        if callable(prepare):
            prepare()

    def _ensure_cached_runner(self):
        with self._init_lock:
            if self._cached_runner is None:
                from trialmark.providers import AnthropicRunner
                self._inner.prepare()
                self._cached_runner = AnthropicRunner(
                    client=_CachingClient(self._inner.client, self._local),
                    base_dir=self._inner.base_dir,
                )
            return self._cached_runner

    def take_usage(self) -> dict | None:
        usage = getattr(self._local, "usage", None)
        self._local.usage = None
        if usage is None:
            return None
        return {
            **usage,
            "response_model": self._local.response_model,
            "user_prompt_sha256": self._local.user_prompt_sha256,
        }

    def estimate_cost(self, model: ModelEntry, case: Case) -> float | None:
        if self._inner is None:
            self._inner = make_runner("anthropic")
        if model.settings.get("prompt_cache", self.prompt_cache):
            pricing = model.settings.get("pricing") or CLAUDE_PRICING_USD
            prefix = "GUIDANCE TEXT:\n" + circular_text() + "\n\n"
            cached = (len(SYSTEM_PROMPT) + len(prefix)) / 4
            fresh = max(0, len(_text(case.input)) - len(prefix)) / 4
            return (
                cached * float(pricing.get("cache_read", pricing.get("input", 0)))
                + fresh * float(pricing.get("input", 0))
                + float(model.settings.get("expected_output_tokens", 400)) * float(pricing.get("output", 0))
            ) / 1e6
        estimate = getattr(self._inner, "estimate_cost", None)
        if callable(estimate):
            return estimate(model, case)
        return None

    def run(self, model: ModelEntry, case: Case) -> RunOutput:
        assert self._inner is not None
        settings = dict(model.settings)
        cached = bool(settings.pop("prompt_cache", self.prompt_cache))
        settings["system"] = SYSTEM_PROMPT
        settings.setdefault("pricing", CLAUDE_PRICING_USD)
        # Claude Sonnet 5.6 rejects temperature, top_p and top_k.
        extra = dict(settings.get("extra") or {})
        extra.pop("temperature", None)
        extra.pop("top_p", None)
        extra.pop("top_k", None)
        settings["extra"] = extra
        live = ModelEntry(id=model.id, provider="anthropic", settings=settings, runner="anthropic")
        self._local.usage = None
        if not cached:
            return self._inner.run(live, case)
        runner = self._ensure_cached_runner()

        def call() -> RunOutput:
            out = runner.run(live, case)
            if self._local.usage is not None:
                out.cost_usd = claude_cost(settings["pricing"], self._local.usage)
                if self._local.usage["cache_creation_input_tokens"] or self._local.usage["cache_read_input_tokens"]:
                    self._warm = True
            return out

        if not self._warm:
            # A cache entry is available only after the first response starts.
            with self._warm_lock:
                return call()
        return call()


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
