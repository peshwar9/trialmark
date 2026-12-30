"""Call a model, or return an offline fixture, for one extraction case.

Used by run_demo.py through Trialmark's run_trial. The python runner can also
call `answer` if you wire this file into a configuration.
"""

from __future__ import annotations

import json
import os
from typing import Any

from trialmark import RunOutput
from trialmark.plugins import make_runner
from trialmark.record import ModelEntry
from trialmark.testset import Case

from mock_outputs import NBFC_CONTROL, bank_output, checker_output, dumps
from prompts import checker_prompt


class ExtractionRunner:
    """Runs the mock extractor or a live Anthropic/OpenAI model."""

    def __init__(
        self,
        mock: bool = False,
        provider: str = "anthropic",
        temperature: float = 0.0,
        checker: bool = False,
    ) -> None:
        self.mock = mock
        self.provider = provider
        self.temperature = temperature
        self.checker = checker
        self.costs_money = not mock
        self._inner = None
        self._bank_calls = 0
        self._control_calls = 0

    def prepare(self) -> None:
        if self.mock:
            return
        self._inner = make_runner(self.provider)
        prepare = getattr(self._inner, "prepare", None)
        if callable(prepare):
            prepare()

    def estimate_cost(self, model: ModelEntry, case: Case) -> float | None:
        if self.mock:
            return 0.0
        if self._inner is None:
            self._inner = make_runner(self.provider)
        estimate = getattr(self._inner, "estimate_cost", None)
        if callable(estimate):
            return estimate(model, case)
        return None

    def run(self, model: ModelEntry, case: Case) -> RunOutput:
        if self.mock:
            return self._mock_run(case)
        assert self._inner is not None
        settings = dict(model.settings)
        extra = dict(settings.get("extra") or {})
        # Claude Sonnet 5.5 and later reject temperature with a 400 error.
        if self.provider != "anthropic":
            extra.setdefault("temperature", self.temperature)
        settings["extra"] = extra
        live = ModelEntry(id=model.id, provider=model.provider, settings=settings, runner=self.provider)
        return self._inner.run(live, case)

    def _mock_run(self, case: Case) -> RunOutput:
        if "control" in case.tags:
            self._control_calls += 1
            payload = NBFC_CONTROL
        else:
            self._bank_calls += 1
            payload = bank_output(self._bank_calls)
        if self.checker:
            extracted = payload if isinstance(payload, dict) else json.loads(payload)
            run_number = self._control_calls if "control" in case.tags else self._bank_calls
            payload = checker_output(extracted, run_number)
        return RunOutput(output=dumps(payload), cost_usd=0.0, latency_ms=1)


class CheckerRunner:
    """Second pass: review one extraction against the circular."""

    def __init__(self, mock: bool = False, provider: str = "anthropic", temperature: float = 0.0) -> None:
        self.mock = mock
        self.provider = provider
        self.temperature = temperature
        self.costs_money = not mock
        self._inner = None
        self._calls = 0

    def prepare(self) -> None:
        if self.mock:
            return
        self._inner = make_runner(self.provider)
        prepare = getattr(self._inner, "prepare", None)
        if callable(prepare):
            prepare()

    def run(self, model: ModelEntry, case: Case) -> RunOutput:
        self._calls += 1
        extracted = case.input if isinstance(case.input, str) else json.dumps(case.input)
        if self.mock:
            try:
                parsed = json.loads(extracted)
            except json.JSONDecodeError:
                parsed = {"applies": False, "obligations": []}
            return RunOutput(output=dumps(checker_output(parsed, self._calls)), cost_usd=0.0, latency_ms=1)
        prompt = checker_prompt(extracted)
        live_case = Case(id=case.id, input=prompt, reference=case.reference, tags=case.tags)
        settings = dict(model.settings)
        extra = dict(settings.get("extra") or {})
        if self.provider != "anthropic":
            extra.setdefault("temperature", self.temperature)
        settings["extra"] = extra
        live = ModelEntry(id=model.id, provider=model.provider, settings=settings, runner=self.provider)
        assert self._inner is not None
        return self._inner.run(live, live_case)


def answer(model_id: str, case_input: Any, settings: dict[str, Any]) -> RunOutput:
    """Python-runner entry point: live extraction, or mock if settings say so."""
    mock = bool(settings.get("mock")) or os.environ.get("TRIALMARK_RBI_MOCK") == "1"
    runner = ExtractionRunner(
        mock=mock,
        provider=str(settings.get("provider") or "anthropic"),
        temperature=float(settings.get("temperature") or 0),
    )
    runner.prepare()
    case = Case(id="case", input=case_input, reference="", tags=tuple(settings.get("tags") or ()))
    model = ModelEntry(id=model_id, settings=settings, runner=str(settings.get("provider") or "anthropic"))
    return runner.run(model, case)
