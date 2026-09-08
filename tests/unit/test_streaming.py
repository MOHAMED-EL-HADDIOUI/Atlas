from connectors.kafka.client import Producer, ensure_topics
from connectors.kafka import bus
from services.execution.cdc import normalize
from services.execution.checkpoints import CheckpointStore
def test_bus_idempotent():
    bus._topics.clear()
    p = Producer()
    p.send("atlas.pipeline.events", {"event_id": "e1", "payload": {}})
    p.send("atlas.pipeline.events", {"event_id": "e1", "payload": {}})
    assert bus.lag("atlas.pipeline.events") == 1
def test_cdc():
    c = normalize({"payload": {"op": "u", "before": {"a": 1}, "after": {"a": 2}}})
    assert c["op"] == "UPDATE"
def test_ckpt(tmp_path):
    s = CheckpointStore(str(tmp_path / "c.db"))
    assert s.claim("k1") and not s.claim("k1")
    assert ensure_topics()["partitions"] == 6
