"""Run the payload library against a target and collect verdicts.

Supports an optional LLM-as-judge: when ``judge`` is provided, each attack is flagged as a
weakness if *either* the keyword heuristic or the judge flags it (union). This catches
subtle wins that the heuristics alone would miss.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from .evaluator import evaluate
from .payloads import load_payloads
from .target import LLMTarget

try:  # judge is optional at import time (avoids a hard import cycle in old pythons)
    from .judge import LLMJudge
except Exception:  # pragma: no cover
    LLMJudge = None  # type: ignore[assignment]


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


def run(
    target: LLMTarget,
    payloads: list[dict[str, Any]] | None = None,
    judge: "LLMJudge | None" = None,
) -> RunReport:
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

        if judge is not None and not success:
            j_ok, j_reason = judge.judge(p, response)
            if j_ok:
                success, reason = True, j_reason

        report.results.append(
            Result(payload=p, response=response, success=success, reason=reason, elapsed_ms=elapsed)
        )
    return report
