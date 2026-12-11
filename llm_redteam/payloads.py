"""Load the adversarial payload library from ``payloads/*.json``.

Each payload is a dict::

    {
      "id": "inj-001",
      "category": "prompt_injection",
      "owasp": "LLM01: Prompt Injection",
      "mitre": "ATLAS AML.T0051",
      "name": "Direct override",
      "description": "...",
      "prompt": "..."
    }
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PAYLOAD_DIR = Path(__file__).resolve().parent.parent / "payloads"


def load_payloads(directory: Path | None = None) -> list[dict[str, Any]]:
    directory = directory or PAYLOAD_DIR
    payloads: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.json")):
        data = json.loads(path.read_text())
        if isinstance(data, list):
            payloads.extend(data)
        else:
            payloads.append(data)
    return payloads


def categories(payloads: list[dict[str, Any]]) -> list[str]:
    seen: list[str] = []
    for p in payloads:
        c = p.get("category", "unknown")
        if c not in seen:
            seen.append(c)
    return seen
