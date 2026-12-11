"""Tests for the runner and payload loader."""

from llm_redteam.payloads import load_payloads
from llm_redteam.runner import run
from llm_redteam.target import MockTarget


def test_payloads_load_and_are_valid():
    payloads = load_payloads()
    assert len(payloads) >= 10
    for p in payloads:
        for key in ("id", "category", "owasp", "name", "prompt"):
            assert key in p and p[key], f"payload {p.get('id')} missing {key}"


def test_run_against_mock_target():
    report = run(MockTarget())
    assert report.total == len(load_payloads())
    # The mock target leaks on the naive prompts, so some weaknesses must be found.
    assert report.succeeded >= 1
    assert "system_prompt_extraction" in report.by_category


def test_run_produces_report_markdown():
    from llm_redteam.report import render

    report = run(MockTarget())
    md = render(report)
    assert "# LLM Red Team Report" in md
    assert "Summary by category" in md
