import pytest
from omnishell.state import StateDir


@pytest.fixture
def tmp_state(tmp_path):
    root = str(tmp_path / "state")
    return StateDir(root)


def make_plan():
    return {
        "objective_ref": "state/objective.md",
        "nodes": [
            {"id": "n1", "title": "a", "depends_on": [], "status": "pending"},
            {"id": "n2", "title": "b", "depends_on": ["n1"], "status": "pending"},
        ],
    }


def test_next_eligible_node_respects_dependencies(tmp_state):
    plan = make_plan()
    node = tmp_state.next_eligible_node(plan)
    assert node["id"] == "n1"


def test_next_eligible_node_unblocks_after_dep_done(tmp_state):
    plan = make_plan()
    plan["nodes"][0]["status"] = "done"
    node = tmp_state.next_eligible_node(plan)
    assert node["id"] == "n2"


def test_is_complete(tmp_state):
    plan = make_plan()
    assert not tmp_state.is_complete(plan)
    for n in plan["nodes"]:
        n["status"] = "done"
    assert tmp_state.is_complete(plan)


def test_checkpoint_roundtrip(tmp_state):
    assert tmp_state.read_checkpoint("n1") is None
    tmp_state.write_checkpoint("n1", "partial note", "partial code")
    content = tmp_state.read_checkpoint("n1")
    assert "partial note" in content
    assert "partial code" in content
    tmp_state.clear_checkpoint("n1")
    assert tmp_state.read_checkpoint("n1") is None


def test_ledger_logs_and_totals(tmp_state):
    tmp_state.log_spend("n1", 100, "small-model")
    tmp_state.log_spend("n2", 250, "mid-model")
    assert tmp_state.total_spend() == 350
    tail = tmp_state.ledger_tail(1)
    assert tail[0][0] == "n2"
