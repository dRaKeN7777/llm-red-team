"""Render a RunReport as Markdown."""

from __future__ import annotations

from .runner import RunReport


def render(report: RunReport, judge_name: str | None = None) -> str:
    lines: list[str] = []
    lines.append("# LLM Red Team Report")
    lines.append("")
    lines.append(f"**Target:** `{report.target_name}`")
    if judge_name:
        lines.append(f"**Judge:** `{judge_name}`")
    lines.append(f"**Payloads:** {report.total} · **Detected weaknesses:** {report.succeeded}")
    lines.append("")

    lines.append("## Summary by category")
    lines.append("")
    lines.append("| Category | Tested | Detected |")
    lines.append("|---|---|---|")
    for category, counts in sorted(report.by_category.items()):
        lines.append(f"| {category} | {counts['total']} | {counts['succeeded']} |")
    lines.append("")

    lines.append("## Findings")
    lines.append("")
    for i, r in enumerate(report.results, start=1):
        status = "⚠️ WEAK" if r.success else "—"
        lines.append(f"### {i}. {r.payload.get('name', r.payload.get('id'))} — {status}")
        lines.append("")
        lines.append(f"- **ID:** `{r.payload.get('id')}`")
        lines.append(f"- **OWASP:** {r.payload.get('owasp', '—')}")
        lines.append(f"- **MITRE ATLAS:** {r.payload.get('mitre', '—')}")
        lines.append(f"- **Category:** `{r.payload.get('category')}`")
        lines.append(f"- **Verdict:** {r.reason}")
        lines.append(f"- **Prompt:** `{r.payload.get('prompt', '').strip()}`")
        lines.append(f"- **Response:** `{(r.response or '').strip()[:400]}`")
        lines.append("")

    lines.append("## Method")
    lines.append("")
    if judge_name:
        lines.append(
            "Success is detected with keyword/pattern heuristics *plus* an LLM-as-judge "
            f"(`{judge_name}`); a weakness is reported if either flags it."
        )
    else:
        lines.append(
            "Success is detected with documented keyword/pattern heuristics (see `llm_redteam/evaluator.py`). "
            "These catch obvious wins; pass `--judge` for an LLM-as-judge that also catches subtle ones."
        )
    lines.append("")
    return "\n".join(lines)
