"""
omnishell.cli
`omnishell plan "<objective>"`  -> writes state/objective.md + state/plan.json
`omnishell run`                 -> executes one burst against the existing plan
`omnishell status`              -> prints node statuses + total token spend
"""
from __future__ import annotations

import argparse
import os

from .models import ModelRegistry
from .planner import generate_plan
from .state import StateDir


def _apply_change(node: dict, model_output: str) -> None:
    """
    Default apply_change: expects the model output to be a full file's
    contents preceded by a first line '# path: <target file>'. This keeps
    OmniShell's default behavior simple and inspectable; projects with
    more complex diffing needs can swap in their own callback by importing
    omnishell.executor.run_burst directly instead of using the CLI.
    """
    lines = model_output.splitlines()
    if lines and lines[0].startswith("# path:"):
        target = lines[0].split("# path:", 1)[1].strip()
        content = "\n".join(lines[1:])
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        with open(target, "w") as f:
            f.write(content)
    else:
        # No path header — write to a review file instead of guessing.
        os.makedirs("state/review", exist_ok=True)
        with open(f"state/review/{node['id']}.out", "w") as f:
            f.write(model_output)


def cmd_plan(args):
    state = StateDir(args.state_dir)
    os.makedirs(args.state_dir, exist_ok=True)
    with open(os.path.join(args.state_dir, "objective.md"), "w") as f:
        f.write(args.objective.strip() + "\n")

    registry = ModelRegistry.from_file(args.models_config)
    plan = generate_plan(args.objective, registry)
    state.save_plan(plan)
    print(f"Plan written to {state.plan_path} ({len(plan['nodes'])} nodes)")


def cmd_run(args):
    state = StateDir(args.state_dir)
    registry = ModelRegistry.from_file(args.models_config)
    from .executor import run_burst

    result = run_burst(
        state, registry, burst_ceiling=args.burst_ceiling,
        apply_change=_apply_change, cwd=args.cwd,
    )
    print(f"Burst finished: {result.stopped_reason}")
    print(f"  completed: {result.nodes_completed}")
    print(f"  blocked:   {result.nodes_blocked}")
    print(f"  tokens used this burst: {result.tokens_used}")


def cmd_status(args):
    state = StateDir(args.state_dir)
    plan = state.load_plan()
    for n in plan["nodes"]:
        print(f"  [{n['status']:^11}] {n['id']}  {n['title']}")
    print(f"Total tokens spent so far: {state.total_spend()}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="omnishell")
    parser.add_argument("--state-dir", default="state")
    parser.add_argument("--models-config", default="models.json")
    parser.add_argument("--cwd", default=".")
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan")
    p_plan.add_argument("objective")
    p_plan.set_defaults(func=cmd_plan)

    p_run = sub.add_parser("run")
    p_run.add_argument("--burst-ceiling", type=int, default=20000)
    p_run.set_defaults(func=cmd_run)

    p_status = sub.add_parser("status")
    p_status.set_defaults(func=cmd_status)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
