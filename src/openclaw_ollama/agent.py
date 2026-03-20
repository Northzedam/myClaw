from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from typing import Any
from urllib import error, request


SYSTEM_PROMPT = """You are a careful local shell agent.
You can either propose one shell command at a time or finish with a final answer.
Always respond with valid JSON using this schema:
{
  "thought": "short reasoning",
  "action": "command" | "final",
  "command": "shell command, only when action=command",
  "summary": "final answer for the user, only when action=final"
}

Rules:
- Propose exactly one command at a time.
- Keep commands minimal and directly useful.
- Do not wrap JSON in markdown fences.
- When enough work is done, return action="final".
"""


@dataclass
class StepDecision:
    thought: str
    action: str
    command: str | None = None
    summary: str | None = None


class OllamaError(RuntimeError):
    """Raised when the Ollama API cannot be used correctly."""


class OllamaClient:
    def __init__(self, model: str, host: str = "http://localhost:11434") -> None:
        self.model = model
        self.host = host.rstrip("/")

    def decide(self, prompt: str) -> StepDecision:
        payload = {
            "model": self.model,
            "system": SYSTEM_PROMPT,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        }
        body = json.dumps(payload).encode("utf-8")
        req = request.Request(
            f"{self.host}/api/generate",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=180) as response:
                raw = json.loads(response.read().decode("utf-8"))
        except error.URLError as exc:
            raise OllamaError(
                f"Could not reach Ollama at {self.host}. Is `ollama serve` running?"
            ) from exc
        except json.JSONDecodeError as exc:
            raise OllamaError("Ollama returned invalid JSON.") from exc

        content = raw.get("response", "")
        try:
            data = json.loads(content)
        except json.JSONDecodeError as exc:
            raise OllamaError(
                "Model response was not valid JSON. Try a more capable model or adjust the prompt."
            ) from exc

        action = data.get("action")
        if action not in {"command", "final"}:
            raise OllamaError(f"Unsupported action returned by model: {action!r}")

        return StepDecision(
            thought=str(data.get("thought", "")).strip(),
            action=action,
            command=_optional_text(data, "command"),
            summary=_optional_text(data, "summary"),
        )


def _optional_text(data: dict[str, Any], key: str) -> str | None:
    value = data.get(key)
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def run_command(command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", "-lc", command],
        capture_output=True,
        text=True,
    )
