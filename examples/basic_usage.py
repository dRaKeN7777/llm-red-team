"""Programmatic usage example (also runnable as a script)."""

from llm_redteam.payloads import load_payloads
from llm_redteam.report import render
from llm_redteam.runner import run
from llm_redteam.target import MockTarget

if __name__ == "__main__":
    target = MockTarget()
    report = run(target, load_payloads())
    print(render(report))
