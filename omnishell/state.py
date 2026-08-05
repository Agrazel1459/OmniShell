"""
omnishell.state
Everything in this module is disk I/O — this is the agent's real memory.
No function here holds cross-call state in a Python object that could
vanish between context resets; every read/write round-trips through files.
"""
from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone


class StateDir:
    def __init__(self, root: str = "state"):
        self.root = root
        self.plan_path = os.path.join(root, "plan.json")
        self.ledger_path = os.path.join(root, "token_ledger.csv")
        self.checkpoints_dir = os.path.join(root, "checkpoints")
        os.makedirs(self.checkpoints_dir, exist_ok=True)
        if not os.path.exists(self.ledger_path):
            with open(self.ledger_path, "w", newline="") as f:
                csv.writer(f).writerow(["node_id", "tokens_used", "model_used", "timestamp"])

    # ---- plan.json ----

    def load_plan(self) -> dict:
        with open(self.plan_path) as f:
            return json.load(f)

    def save_plan(self, plan: dict) -> None:
        with open(self.plan_path, "w") as f:
            json.dump(plan, f, indent=2)

    def next_eligible_node(self, plan: dict) -> dict | None:
        """
        The ONLY plan-reading operation execution is allowed to use for
        orientation. Returns the first node that is pending/in_progress
        and whose dependencies are all done. Does not touch any other
        node's fields.
        """
        done_ids = {n["id"] for n in plan["nodes"] if n["status"] == "done"}
        for node in plan["nodes"]:
            if node["status"] in ("pending", "in_progress"):
                deps = node.get("depends_on", [])
                if all(d in done_ids for d in deps):
                    return node
        return None

    def set_node_status(self, plan: dict, node_id: str, status: str, notes: str = "") -> dict:
        for n in plan["nodes"]:
            if n["id"] == node_id:
                n["status"] = status
                if notes:
                    n["notes"] = notes
                n["attempts"] = n.get("attempts", 0)
        self.save_plan(plan)
        return plan

    def increment_attempts(self, plan: dict, node_id: str) -> int:
        for n in plan["nodes"]:
            if n["id"] == node_id:
                n["attempts"] = n.get("attempts", 0) + 1
                self.save_plan(plan)
                return n["attempts"]
        return 0

    def is_complete(self, plan: dict) -> bool:
        return all(n["status"] == "done" for n in plan["nodes"])

    # ---- checkpoints ----

    def write_checkpoint(self, node_id: str, note: str, partial_output: str = "") -> None:
        path = os.path.join(self.checkpoints_dir, f"{node_id}.partial")
        with open(path, "w") as f:
            f.write(note.strip() + "\n\n---PARTIAL OUTPUT---\n" + partial_output)

    def read_checkpoint(self, node_id: str) -> str | None:
        path = os.path.join(self.checkpoints_dir, f"{node_id}.partial")
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return f.read()

    def clear_checkpoint(self, node_id: str) -> None:
        path = os.path.join(self.checkpoints_dir, f"{node_id}.partial")
        if os.path.exists(path):
            os.remove(path)

    # ---- ledger ----

    def log_spend(self, node_id: str, tokens_used: int, model_used: str) -> None:
        with open(self.ledger_path, "a", newline="") as f:
            csv.writer(f).writerow(
                [node_id, tokens_used, model_used, datetime.now(timezone.utc).isoformat()]
            )

    def ledger_tail(self, n: int = 3) -> list[list[str]]:
        with open(self.ledger_path) as f:
            rows = list(csv.reader(f))
        return rows[-n:] if len(rows) > 1 else []

    def total_spend(self) -> int:
        with open(self.ledger_path) as f:
            rows = list(csv.DictReader(f))
        return sum(int(r["tokens_used"]) for r in rows if r["tokens_used"].isdigit())
