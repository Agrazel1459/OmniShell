import omnishell.executor as executor_mod
import pytest
from omnishell.models import ModelRegistry, ModelSpec
from omnishell.state import StateDir


def make_registry():
    specs = [
        ModelSpec(name="cheap", model_class="trivial", base_url="http://x",
                   model_id="m1", api_key_env="X_KEY"),
        ModelSpec(name="mid", model_class="moderate", base_url="http://x",
                   model_id="m2", api_key_env="X_KEY"),
        ModelSpec(name="frontier", model_class="hard", base_url="http://x",
                   model_id="m3", api_key_env="X_KEY"),
    ]
    return ModelRegistry(specs)


@pytest.fixture
def state(tmp_path):
    return StateDir(str(tmp_path / "state"))


def write_plan(state, nodes):
    state.save_plan({"objective_ref": "x", "nodes": nodes})


def test_burst_completes_simple_two_node_plan(state, monkeypatch, tmp_path):
    write_plan(state, [
        {"id": "n1", "title": "make a", "depends_on": [], "model_class": "trivial",
         "verify_cmd": "true", "status": "pending", "attempts": 0},
        {"id": "n2", "title": "make b", "depends_on": ["n1"], "model_class": "moderate",
         "verify_cmd": "true", "status": "pending", "attempts": 0},
    ])

    monkeypatch.setattr(
        executor_mod, "call_model",
        lambda spec, sys_p, user_p, max_tokens=2000: {"text": "ok", "input_tokens": 10, "output_tokens": 5},
    )

    result = executor_mod.run_burst(state, make_registry(), burst_ceiling=20000, cwd=str(tmp_path))

    assert result.stopped_reason == "complete"
    assert result.nodes_completed == ["n1", "n2"]
    plan = state.load_plan()
    assert all(n["status"] == "done" for n in plan["nodes"])


def test_burst_stops_at_budget_ceiling(state, monkeypatch, tmp_path):
    nodes = [
        {"id": f"n{i}", "title": f"t{i}", "depends_on": [f"n{i-1}"] if i > 1 else [],
         "model_class": "trivial", "verify_cmd": "true", "status": "pending", "attempts": 0}
        for i in range(1, 6)
    ]
    write_plan(state, nodes)

    monkeypatch.setattr(
        executor_mod, "call_model",
        lambda spec, sys_p, user_p, max_tokens=2000: {"text": "ok", "input_tokens": 3000, "output_tokens": 3000},
    )

    result = executor_mod.run_burst(state, make_registry(), burst_ceiling=10000, cwd=str(tmp_path))

    assert result.stopped_reason in ("budget",)
    assert len(result.nodes_completed) < 5  # did not finish everything in one burst


def test_burst_resumes_from_checkpoint_across_calls(state, monkeypatch, tmp_path):
    write_plan(state, [
        {"id": "n1", "title": "flaky", "depends_on": [], "model_class": "trivial",
         "verify_cmd": "true", "status": "pending", "attempts": 0},
    ])

    calls = {"count": 0}

    def flaky_call(spec, sys_p, user_p, max_tokens=2000):
        calls["count"] += 1
        return {"text": "ok", "input_tokens": 5, "output_tokens": 5}

    monkeypatch.setattr(executor_mod, "call_model", flaky_call)

    r1 = executor_mod.run_burst(state, make_registry(), cwd=str(tmp_path))
    assert r1.stopped_reason == "complete"

    # second burst on an already-complete plan should report complete immediately
    r2 = executor_mod.run_burst(state, make_registry(), cwd=str(tmp_path))
    assert r2.stopped_reason == "complete"
    assert r2.nodes_completed == []


def test_node_blocks_after_repeated_verify_failure_with_no_escalation(state, monkeypatch, tmp_path):
    write_plan(state, [
        {"id": "n1", "title": "always fails", "depends_on": [], "model_class": "hard",
         "verify_cmd": "false", "status": "pending", "attempts": 0},
    ])
    monkeypatch.setattr(
        executor_mod, "call_model",
        lambda spec, sys_p, user_p, max_tokens=2000: {"text": "ok", "input_tokens": 1, "output_tokens": 1},
    )
    result = executor_mod.run_burst(state, make_registry(), cwd=str(tmp_path))
    assert "n1" in result.nodes_blocked
    plan = state.load_plan()
    assert [n for n in plan["nodes"] if n["id"] == "n1"][0]["status"] == "blocked"
