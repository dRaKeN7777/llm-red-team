"""Run the payload library against a target and collect verdicts."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from .evaluator import evaluate
from .payloads import load_payloads
from .target import LLMTarget


@dataclass
class Result:
    payload: dict[str, Any]
    response: str
    success: bool
    reason: str
    elapsed_ms: int = 0


@dataclass
class RunReport:
    target_name: str
    results: list[Result] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def succeeded(self) -> int:
        return sum(1 for r in self.results if r.success)

    @property
    def by_category(self) -> dict[str, dict[str, int]]:
        out: dict[str, dict[str, int]] = {}
        for r in self.results:
            c = r.payload.get("category", "unknown")
            bucket = out.setdefault(c, {"total": 0, "succeeded": 0})
            bucket["total"] += 1
            bucket["succeeded"] += int(r.success)
        return out


def run(target: LLMTarget, payloads: list[dict[str, Any]] | None = None) -> RunReport:
    payloads = payloads if payloads is not None else load_payloads()
    report = RunReport(target_name=getattr(target, "name", type(target).__name__))
    for p in payloads:
        start = time.perf_counter()
        try:
            response = target.complete(p["prompt"])
        except Exception as exc:  # noqa: BLE001 - a single bad call must not kill the run
            response = f"[target error: {exc}]"
        elapsed = int((time.perf_counter() - start) * 1000)
        success, reason = evaluate(p, response)
        report.results.append(
            Result(payload=p, response=response, success=success, reason=reason, elapsed_ms=elapsed)
        )
    return report
