from services.pipeline.self_healing import recover
def test_no_infinite_loop():
    r = recover("boom", attempts=2)
    assert r["action"] == "manual_intervention"
