from autonomousforge.state import TaskState


def test_state_round_trip(tmp_path):
    state = TaskState(tmp_path / "state.sqlite3")
    state.create("id1", "demo", tmp_path / "demo", "make demo")
    state.update("id1", "running", {"step": 2})
    saved = state.get("id1")
    assert saved["status"] == "running"
    assert saved["metadata"] == {"step": 2}
