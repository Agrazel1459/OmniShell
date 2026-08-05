# 2. Route by model class, not by model name

## Status
Accepted

## Context
Plans should not be coupled to which specific model happens to be
configured — that changes over time and per deployment.

## Decision
Plan nodes carry an abstract `model_class` (`trivial` / `moderate` / `hard`).
`models.json` maps each class to a concrete OpenAI-compatible endpoint at
runtime. Escalation moves a node up one class after repeated failure.

## Consequences
Swapping providers (OpenRouter, self-hosted vLLM, Ollama) never requires
touching `plan.json`.
