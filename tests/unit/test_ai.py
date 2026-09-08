from apps.ai.engine import propose, gated_execute
from apps.ai import agents, safety
from apps.ai.eval import evaluate
def test_gate():
    p = propose("compact", {"datasets": ["d1"]}, 0.9)
    assert p["confidence"] == 0.9
    assert gated_execute(p, [lambda _: (False, "bad")])["executed"] is False
    safety.check_tool("dry_run")
    assert evaluate([1, 1, 0], [1, 0, 0])["precision"] >= 0.5
    assert agents.architect_agent({"rows": 10})["engine"] == "duckdb"
