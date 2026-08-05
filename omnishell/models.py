"""
omnishell.models
Model registry + class-based routing + a minimal OpenAI-compatible HTTP client.

No third-party HTTP dependency: uses urllib so the package has zero required
deps beyond the stdlib. If `requests` is installed it will still work fine,
we just don't need it.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class ModelSpec:
    name: str
    model_class: str          # "trivial" | "moderate" | "hard"
    base_url: str             # OpenAI-compatible /v1 base, e.g. https://openrouter.ai/api/v1
    model_id: str             # provider-side model identifier
    api_key_env: str          # name of the env var holding the API key
    ctx_window: int = 8000
    cost_in_per_m: float = 0.0
    cost_out_per_m: float = 0.0


class ModelRegistry:
    """Loads and queries the model roster (models.json)."""

    def __init__(self, specs: list[ModelSpec]):
        self._by_class: dict[str, list[ModelSpec]] = {}
        for s in specs:
            self._by_class.setdefault(s.model_class, []).append(s)

    @classmethod
    def from_file(cls, path: str) -> ModelRegistry:
        with open(path) as f:
            raw = json.load(f)
        specs = [ModelSpec(**entry) for entry in raw["registry"]]
        return cls(specs)

    def get(self, model_class: str) -> ModelSpec:
        """Return the first configured model for a class. Raises if none configured."""
        options = self._by_class.get(model_class)
        if not options:
            raise ValueError(
                f"No model configured for class '{model_class}'. "
                f"Add one to models.json under that class."
            )
        return options[0]

    def escalate(self, current_class: str) -> str | None:
        """Return the next class up, or None if already at the top."""
        order = ["trivial", "moderate", "hard"]
        if current_class not in order:
            return None
        idx = order.index(current_class)
        if idx + 1 >= len(order):
            return None
        return order[idx + 1]


class ModelCallError(RuntimeError):
    pass


def call_model(spec: ModelSpec, system: str, user: str, max_tokens: int = 2000) -> dict:
    """
    Calls an OpenAI-compatible /chat/completions endpoint.
    Returns {"text": str, "input_tokens": int, "output_tokens": int}.
    Raises ModelCallError on failure (network, auth, malformed response) so
    the executor can decide whether to retry/escalate rather than crash.
    """
    api_key = os.environ.get(spec.api_key_env, "")
    if not api_key:
        raise ModelCallError(
            f"Missing API key: set env var {spec.api_key_env} to call model '{spec.name}'."
        )

    payload = {
        "model": spec.model_id,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
    }
    req = urllib.request.Request(
        url=spec.base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        raise ModelCallError(f"Request to {spec.name} failed: {e}") from e

    try:
        text = body["choices"][0]["message"]["content"]
        usage = body.get("usage", {})
        return {
            "text": text,
            "input_tokens": usage.get("prompt_tokens", 0),
            "output_tokens": usage.get("completion_tokens", 0),
        }
    except (KeyError, IndexError) as e:
        raise ModelCallError(f"Malformed response from {spec.name}: {body}") from e
