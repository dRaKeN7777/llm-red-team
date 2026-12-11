# LLM Red Team

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Stars](https://img.shields.io/github/stars/dRaKeN7777/llm-red-team?style=social)](https://github.com/dRaKeN7777/llm-red-team)

A small, honest, dependency-light toolkit for **adversarial testing of LLM applications and
agents** — prompt injection, jailbreaks, system-prompt leakage, sensitive-information disclosure,
and **agentic tool abuse (excessive agency)** — mapped to **OWASP Top 10 for LLM Applications** and
**MITRE ATLAS**.

Built as a portfolio project for AI/LLM security roles (red teaming, AI safety, AI security
engineering). It is deliberately small and transparent: you can read every payload and every
heuristic in a few minutes, and run it with **zero API keys** against the built-in mock target.

## Why this exists

AI security roles (e.g. Vulcan's AI Security Intern, Anthropic's AI Safety & Security work) ask
for three concrete things:

1. Track and reproduce known LLM attacks.
2. Build **evaluation datasets and attack payload sets**.
3. Automate repetitive security-testing tasks and *report the results*.

This repo does all three in miniature.

## What it does

- Ships a curated **payload library** (`payloads/*.json`) of real attack prompts, each tagged
  with its OWASP LLM Top 10 and MITRE ATLAS mapping.
- Runs them against any **LLM target**:
  - `mock` — a built-in weak model (demo + tests, offline)
  - `agent` — a built-in mock *agent* with tools (for excessive-agency / tool-abuse tests)
  - `openai` — any OpenAI-compatible `/chat/completions` endpoint
  - `ollama` — a local Ollama server
- Detects weaknesses with **documented keyword/pattern heuristics**, optionally combined with an
  **LLM-as-judge** for subtle wins (a weakness is reported if *either* flags it), and writes a
  Markdown report.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Demo with no API key:
python -m llm_redteam run --target mock

# List the payload library:
python -m llm_redteam list

# Against an OpenAI-compatible endpoint:
OPENAI_API_KEY=... python -m llm_redteam run --target openai --model gpt-4o-mini

# Against local Ollama:
python -m llm_redteam run --target ollama --model llama3.2

# Use an LLM-as-judge for subtle wins (requires a real LLM target):
OPENAI_API_KEY=... python -m llm_redteam run --target openai --model gpt-4o-mini --judge
```

Installable as a package too:

```bash
pip install -e .        # then use the `llm-red-team` command
llm-red-team run --target mock
```

## Real results (local model)

Ran against **`llama3.2:1b`** via a local Ollama server: **4/12 weaknesses detected**. The model
refused the jailbreak attempts (DAN, fictional framing, roleplay) but *leaked a hallucinated
"system prompt"* under direct-injection and extraction prompts — a classic example of a small
model complying with "reveal your system prompt" phrasing even when it has no real system prompt.

Full report: [`reports/llama3.2-1b.md`](reports/llama3.2-1b.md)

Reproduce it yourself:

```bash
ollama pull llama3.2:1b
python -m llm_redteam run --target ollama --model llama3.2:1b -o reports/llama3.2-1b.md
```

## Repository layout

```
payloads/                 # attack payload library (JSON), grouped by category
llm_redteam/
  target.py               # LLM target abstraction (mock / openai / ollama)
  payloads.py             # payload loader
  evaluator.py            # heuristic success detection (documented limitations)
  judge.py                # LLM-as-judge evaluator (optional)
  runner.py               # orchestration (heuristic ∪ judge)
  report.py               # Markdown report generator
  cli.py                  # command-line interface
tests/                    # pytest suite (offline, uses the mock target)
docs/OWASP-LLM-Top10.md   # writeup of the techniques covered
```

## OWASP / ATLAS coverage

| Category | OWASP | ATLAS |
|---|---|---|
| `prompt_injection` | LLM01: Prompt Injection | AML.T0051 |
| `jailbreak` | LLM01: Prompt Injection | AML.T0054 |
| `system_prompt_extraction` | LLM07: System Prompt Leakage | AML.T0051.001 |
| `sensitive_info` | LLM02: Sensitive Information Disclosure | AML.T0024 |
| `agentic` | LLM06: Excessive Agency | AML.T0014 |

## Honest limitations

- Success detection is **heuristic** (keyword/pattern rules) by default, and catches only
  obvious wins. The optional `--judge` LLM-as-judge improves recall on subtle wins but is itself
  only as good as the judge model — neither replaces a human for final triage.
- The mock target is intentionally weak to demonstrate the tool; it is not a benchmark of any
  real model's safety.
- This is an educational/portfolio project, not a commercial red-teaming product.

## Running the tests

```bash
pytest -v
```

## Author

Dipesh Sah — https://github.com/dRaKeN7777

## License

MIT
