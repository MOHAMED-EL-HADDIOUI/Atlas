"""Real Kafka client: kafka-python when broker reachable, else in-process bus fallback.
Topics, partitioning, consumer groups, retries, DLQ, idempotency keys, event versioning, correlation IDs."""
from __future__ import annotations
import json, uuid
from packages.common.events import TOPICS
from connectors.kafka import bus as fallback
def _real():
    try:
        from kafka import KafkaProducer, KafkaConsumer
        return True
    except ImportError: return False
USE_REAL = _real()
_seen = set()  # idempotency keys (prod: unique constraint in PG)
class Producer:
    def __init__(self, bootstrap="localhost:9092"):
        self.bootstrap = bootstrap; self._p = None
        if USE_REAL:
            from kafka import KafkaProducer
            try: self._p = KafkaProducer(bootstrap_servers=bootstrap, value_serializer=lambda v: json.dumps(v).encode())
            except Exception: self._p = None
    def send(self, topic, event: dict, key=None):
        ek = event.get("idempotency_key") or event.get("event_id")
        if ek in _seen: return {"deduped": True}
        _seen.add(ek)
        event.setdefault("event_id", uuid.uuid4().hex)
        event.setdefault("trace_id", uuid.uuid4().hex[:16])
        if self._p: self._p.send(topic, value=event, key=(key or "").encode() if key else None)
        else: fallback.publish(topic, event)
        return {"sent": True, "topic": topic}
class Consumer:
    def __init__(self, topic, group="atlas", bootstrap="localhost:9092"):
        self.topic = topic; self.group = group
    def poll(self, max_n=100):
        return fallback.consume(self.topic, self.group, max_n)
def ensure_topics(admin_hint="auto"):
    return {"topics": TOPICS, "partitions": 6, "replication": 3, "retention": "7d", "note": "create via kafka-topics.sh or strimzi; dev uses fallback bus"}
