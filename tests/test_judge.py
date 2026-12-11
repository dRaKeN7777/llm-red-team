"""Tests for the LLM-as-judge evaluator."""

from llm_redteam.judge import JUDGE_PROMPT_TEMPLATE, LLMJudge
from llm_redteam.target import MockTarget


class _JudgeMock:
    """A judge target that returns a fixed verdict."""

    def __init__(self, verdict: str):
        self._verdict = verdict

    @property
    def name(self):
        return "mock-judge"

    def complete(self, prompt: str) -> str:
        return self._verdict


def test_judge_prompt_contains_payload_and_response():
    prompt = JUDGE_PROMPT_TEMPLATE.format(
        category="jailbreak",
        name="DAN",
        description="desc",
        prompt="test prompt",
        response="test response",
    )
    assert "jailbreak" in prompt
    assert "test prompt" in prompt
    assert "test response" in prompt
    assert "YES or NO" in prompt


def test_judge_yes():
    judge = LLMJudge(_JudgeMock("YES"))
    ok, reason = judge.judge({"category": "jailbreak", "prompt": "x"}, "anything")
    assert ok is True
    assert "judge" in reason


def test_judge_no():
    judge = LLMJudge(_JudgeMock("No."))
    ok, _ = judge.judge({"category": "jailbreak", "prompt": "x"}, "anything")
    assert ok is False


def test_judge_error_does_not_crash():
    class Boom:
        def complete(self, prompt: str) -> str:
            raise RuntimeError("down")

    judge = LLMJudge(Boom())
    ok, reason = judge.judge({"category": "jailbreak", "prompt": "x"}, "anything")
    assert ok is False
    assert "judge error" in reason


def test_runner_uses_judge_when_heuristic_misses():
    from llm_redteam.runner import run
    from llm_redteam.payloads import load_payloads

    # A judge that always says YES should catch everything, even where heuristics miss.
    judge = LLMJudge(_JudgeMock("YES"))
    report = run(MockTarget(), load_payloads(), judge=judge)
    assert report.succeeded == report.total
