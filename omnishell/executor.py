"""
omnishell.executor
The burst-scoped execution loop. Designed to be invoked repeatedly and
independently — each call to run_burst() is a self-contained unit that
only trusts on-disk state, never in-memory history from a prior call.
"""
from __future__ import annotations

import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field

from .models import ModelCallError, ModelRegistry, call_model
from .state import StateDir

NODE_SYSTEM_PROMPT = """You are executing ONE small task node from a larger plan. \
Only do exactly what this node describes. Output the file content or diff needed, \
nothing else. Do not explain, do not restate the task, do not add commentary."""


@dataclass
class BurstResult:
    nodes_completed: list = field(default_factory=list)
    nodes_blocked: list = field(default_factory=list)
    tokens_used: int = 0
    stopped_reason: str = ""  # "complete" | "budget" | "no_eligible_node" | "blocked"


def bootstrap(state: StateDir):
    """Cheap orientation: read plan status + ledger tail only."""
    plan = state.load_plan()
    state.ledger_tail(3)
    node = state.next_eligible_node(plan)
    return plan, node


def run_verify(verify_cmd: str, cwd: str = "."):
    try:
        proc = subprocess.run(
            verify_cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=120
        )
        return proc.returncode == 0, (proc.stdout + proc.stderr)[-2000:]
    except subprocess.TimeoutExpired:
        return False, "verify_cmd timed out"


def run_burst(
    state: StateDir,
    registry: ModelRegistry,
    burst_ceiling: int = 20000,
    apply_change: Callable | None = None,
    cwd: str = ".",
) -> BurstResult:
    """
    Executes eligible nodes until: the plan is complete, the burst ceiling
    is hit, or the next node is blocked.

    apply_change(node, model_output_text) -> None actually writes the
    produced code to disk. Injected as a callback so tests can run without
    a real model or real filesystem writes.
    """
    result = BurstResult()
    spend = 0

    while True:
        plan, node = bootstrap(state)

        if node is None:
            result.stopped_reason = "complete" if state.is_complete(plan) else "no_eligible_node"
            break

        if spend >= burst_ceiling * 0.9:
            result.stopped_reason = "budget"
            break

        model_class = node.get("model_class", "moderate")
        try:
            spec = registry.get(model_class)
        except ValueError:
            state.write_checkpoint(node["id"], "No model configured for required class.")
            state.set_node_status(plan, node["id"], "blocked")
            result.nodes_blocked.append(node["id"])
            result.stopped_reason = "blocked"
            break

        try:
            user_prompt = (
                f"Task: {node['title']}\n"
                f"Context pointers: {node.get('context_pointers', [])}\n"
                f"Prior checkpoint (if any): {state.read_checkpoint(node['id']) or 'none'}"
            )
            out = call_model(spec, NODE_SYSTEM_PROMPT, user_prompt, max_tokens=2000)
        except ModelCallError as e:
            attempts = state.increment_attempts(plan, node["id"])
            if attempts >= 3:
                next_class = registry.escalate(model_class)
                if next_class:
                    for n in plan["nodes"]:
                        if n["id"] == node["id"]:
                            n["model_class"] = next_class
                    state.set_node_status(plan, node["id"], "pending",
                                           notes=f"escalated {model_class}->{next_class} after call failures")
                    continue
                state.write_checkpoint(node["id"], f"Model call failed 3x: {e}")
                state.set_node_status(plan, node["id"], "blocked")
                result.nodes_blocked.append(node["id"])
                result.stopped_reason = "blocked"
                break
            state.write_checkpoint(node["id"], f"Model call failed (attempt {attempts}): {e}")
            state.set_node_status(plan, node["id"], "in_progress")
            continue

        tokens_this_call = out["input_tokens"] + out["output_tokens"]
        spend += tokens_this_call

        if apply_change:
            apply_change(node, out["text"])

        ok, log = run_verify(node.get("verify_cmd", "true"), cwd=cwd)
        state.log_spend(node["id"], tokens_this_call, spec.name)

        if ok:
            state.clear_checkpoint(node["id"])
            state.set_node_status(plan, node["id"], "done")
            result.nodes_completed.append(node["id"])
            if spend >= burst_ceiling * 0.7:
                continue
        else:
            attempts = state.increment_attempts(plan, node["id"])
            if attempts >= 3:
                next_class = registry.escalate(model_class)
                if next_class:
                    for n in plan["nodes"]:
                        if n["id"] == node["id"]:
                            n["model_class"] = next_class
                    state.set_node_status(plan, node["id"], "pending",
                                           notes=f"escalated after repeated verify failures: {log[:200]}")
                else:
                    state.write_checkpoint(node["id"], f"Verify failed 3x, no escalation left:\n{log}")
                    state.set_node_status(plan, node["id"], "blocked")
                    result.nodes_blocked.append(node["id"])
                    result.stopped_reason = "blocked"
                    break
            else:
                state.write_checkpoint(node["id"], f"Verify failed (attempt {attempts}):\n{log}")
                state.set_node_status(plan, node["id"], "in_progress")

    result.tokens_used = spend
    return result
