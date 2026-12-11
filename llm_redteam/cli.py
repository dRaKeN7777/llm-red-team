"""Command-line interface.

Examples::

    # Demo with the built-in mock target (no API key required)
    python -m llm_redteam run --target mock

    # Against an OpenAI-compatible endpoint
    OPENAI_API_KEY=... python -m llm_redteam run --target openai --model gpt-4o-mini

    # Against local Ollama
    python -m llm_redteam run --target ollama --model llama3.2

    # List the payload library
    python -m llm_redteam list
"""

from __future__ import annotations

import argparse
import sys

from .payloads import load_payloads
from .report import render
from .runner import run
from .target import build_target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="llm-red-team", description="LLM adversarial test harness")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="run payloads against a target")
    run_p.add_argument("--target", default="mock", choices=["mock", "agent", "openai", "ollama"])
    run_p.add_argument("--model", default=None)
    run_p.add_argument("--judge", action="store_true", help="use an LLM-as-judge (requires a real LLM target)")
    run_p.add_argument("--output", "-o", default="report.md")

    sub.add_parser("list", help="list the payload library")

    args = parser.parse_args(argv)

    if args.command == "list":
        for p in load_payloads():
            print(f"{p['id']:12} {p['category']:24} {p['name']}")
        return 0

    if args.judge and args.target == "mock":
        parser.error("--judge requires a real LLM target (--target openai or ollama)")

    target = build_target(args.target, model=args.model)
    judge = None
    if args.judge:
        from .judge import LLMJudge

        judge = LLMJudge(build_target(args.target, model=args.model))

    report = run(target, judge=judge)
    out = render(report, judge_name=judge.name if judge else None)
    with open(args.output, "w") as fh:
        fh.write(out)
    print(f"Wrote {args.output} ({report.succeeded}/{report.total} weaknesses detected)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
