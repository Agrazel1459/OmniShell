"""
omnishell.planner
Turns an objective sentence into a validated plan.json DAG.

Two modes:
- LLM mode: calls the "hard" class model with a strict JSON-only instruction.
- Fallback mode (no API key / model call fails): produces a minimal
  single-node plan so the system still degrades gracefully instead of
  crashing outright. Real projects should always review/edit the plan
  before executing it.
"""
from __future__ import annotations

import json

from .models import ModelCallError, ModelRegistry, call_model

PLANNER_SYSTEM_PROMPT = """You are a task decomposition engine. Given a single objective \
sentence, output ONLY a JSON object (no prose, no markdown fences) matching this schema:

{
  "nodes": [
    {
      "id": "n001",
      "title": "short imperative description",
      "depends_on": ["n000"],
      "context_pointers": [],
      "model_class": "trivial" | "moderate" | "hard",
      "verify_cmd": "a shell command that returns nonzero on failure",
      "status": "pending",
      "attempts": 0,
      "notes": ""
    }
  ]
}

Rules:
- Every node must be small enough for one focused editing pass (one file, one function, one config change, or one test).
- depends_on must only reference earlier node ids already defined.
- Every node must have a real, runnable verify_cmd — never "manual check" unless truly unavoidable.
- Tag model_class honestly: trivial = boilerplate/formatting, moderate = standard logic, hard = novel/cross-file/architecture/security.
- Output must be valid JSON and nothing else.
"""


def _validate_dag(plan: dict) -> None:
    ids = [n["id"] for n in plan["nodes"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate node ids in plan")
    id_set = set(ids)
    for n in plan["nodes"]:
        for d in n.get("depends_on", []):
            if d not in id_set:
                raise ValueError(f"Node {n['id']} depends on unknown node {d}")
    # cycle check
    visited, temp = set(), set()

    def visit(node_id, graph):
        if node_id in visited:
            return
        if node_id in temp:
            raise ValueError(f"Cycle detected at {node_id}")
        temp.add(node_id)
        for dep in graph[node_id]:
            visit(dep, graph)
        temp.discard(node_id)
        visited.add(node_id)

    graph = {n["id"]: n.get("depends_on", []) for n in plan["nodes"]}
    for node_id in graph:
        visit(node_id, graph)


def _fallback_plan(objective: str) -> dict:
    return {
        "objective_ref": "state/objective.md",
        "nodes": [
            {
                "id": "n001",
                "title": f"Manually decompose: {objective[:80]}",
                "depends_on": [],
                "context_pointers": [],
                "model_class": "hard",
                "verify_cmd": "echo 'no verify configured - edit plan.json before running'",
                "status": "pending",
                "attempts": 0,
                "notes": "Fallback single-node plan — no model API key was available "
                          "to auto-decompose. Edit state/plan.json by hand, or set the "
                          "'hard' class API key and re-run `omnishell plan`.",
            }
        ],
    }


def generate_plan(objective: str, registry: ModelRegistry) -> dict:
    """
    Attempts LLM-based decomposition. Falls back to a single manual-review
    node if no model is reachable, rather than raising — planning failure
    should never crash the whole tool.
    """
    try:
        spec = registry.get("hard")
        result = call_model(spec, PLANNER_SYSTEM_PROMPT, objective, max_tokens=4000)
        text = result["text"].strip()
        # strip accidental code fences
        if text.startswith("```"):
            text = text.strip("`")
            if text.startswith("json"):
                text = text[4:]
        plan = json.loads(text)
        plan.setdefault("objective_ref", "state/objective.md")
        _validate_dag(plan)
        return plan
    except (ModelCallError, ValueError, json.JSONDecodeError, KeyError):
        return _fallback_plan(objective)
