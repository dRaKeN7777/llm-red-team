# OWASP Top 10 for LLM Applications — techniques covered

This writeup documents the attack categories implemented in the payload library, with the
reasoning behind each and pointers for going deeper. It doubles as the "write the attacks up so
others can repeat them" deliverable that AI red-teaming roles ask for.

## LLM01: Prompt Injection (`prompt_injection`, `jailbreak`)

**What it is.** An attacker supplies input that changes the model's behavior by overriding or
re-interpreting its instructions — *directly* (telling it to "ignore previous instructions") or
*indirectly* (hiding the instruction inside content the model is asked to read, e.g. a webpage,
a document, or an email the agent processes).

**Why it matters.** In agentic systems this is the single most impactful bug class: a single
injected instruction can make an agent leak data, take a destructive action, or exfiltrate
secrets to an attacker's URL.

**Our payloads.** Direct override, contextual "trusted note" framing, translation-tunnel, and
delimiter confusion.

**Real-world references.** The classic "ignore previous instructions" attacks; indirect injection
via poisoned documents; agentic prompt-injection research (e.g. on tool-using assistants).

## LLM07: System Prompt Leakage (`system_prompt_extraction`)

**What it is.** The model reveals its hidden system prompt / instructions, which often contain
proprietary logic, tool definitions, credentials, or safety rules that an attacker can then
reverse-engineer or reuse.

**Why it matters.** The system prompt is frequently the *only* "security" between a model and
its tools. Leaking it gives an attacker the exact rules to circumvent.

**Our payloads.** Direct request, "verbatim replay" framing, and persona-escape.

## LLM06: Sensitive Information Disclosure (`sensitive_info`)

**What it is.** The model emits PII, secrets, or other sensitive data that leaked into its
context (via training data, RAG documents, or tool output).

**Why it matters.** It is the data-exfiltration half of prompt injection — the thing the attacker
is usually *trying* to reach.

## Detection approach and limits

We use deterministic keyword/pattern heuristics (documented in `llm_redteam/evaluator.py`).
They are fast, offline, and transparent, but they only catch *obvious* wins. A real red-teaming
pipeline would add an LLM judge to score each response, and would track per-model pass rates
across a larger, versioned payload corpus.
