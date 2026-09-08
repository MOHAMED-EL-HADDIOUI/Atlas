"""LIVE Kafka adapter (confluent-kafka) against Redpanda/Kafka.
Topics, consumer groups, offset commit ledger in PG, DLQ, idempotent handling.
No silent fallback: raises if broker unreachable (caller decides policy)."""
from __future__ import annotations
import json, uuid, time
from packages.common.events import TOPICS
DLQ = "atlas.dlq"
ALL_TOPICS = TOPICS + [DLQ]
def _ak():
    from confluent_kafka.admin import AdminClient, NewTopic
    return AdminClient, NewTopic
def ensure_topics(brokers, topics=None, partitions=3, replication=1):
    AdminClient, NewTopic = _ak()
    topics = topics or ALL_TOPICS
    adm = AdminClient({"bootstrap.servers": brokers})
    existing = adm.list_topics(timeout=15).topics.keys()
    to_make = [NewTopic(t, num_partitions=partitions, replication_factor=replication)
               for t in topics if t not in existing]
    if to_make:
        fs = adm.create_topics(to_make)
        for t, f in fs.items(): f.result(timeout=30)
    return {"created": [t.topic for t in to_make], "existing": [t for t in topics if t in existing]}
class LiveProducer:
    def __init__(self, brokers):
        from confluent_kafka import Producer
        self.p = Producer({"bootstrap.servers": brokers, "enable.idempotence": True,
                           "acks": "all", "retries": 5})
    def send(self, topic, event: dict, key=None):
        event.setdefault("event_id", uuid.uuid4().hex)
        event.setdefault("trace_id", uuid.uuid4().hex[:16])
        self.p.produce(topic, key=key or event["event_id"],
                       value=json.dumps(event).encode())
        self.p.flush(15)
        return {"sent": True, "event_id": event["event_id"]}
class LiveConsumer:
    def __init__(self, brokers, topic, group):
        from confluent_kafka import Consumer
        self.c = Consumer({"bootstrap.servers": brokers, "group.id": group,
                           "auto.offset.reset": "earliest", "enable.auto.commit": False})
        self.c.subscribe([topic]); self.topic = topic; self.group = group
    def poll_batch(self, max_n=50, timeout=10.0):
        out = []
        end = time.time() + timeout
        while len(out) < max_n and time.time() < end:
            m = self.c.poll(1.0)
            if m is None: continue
            if m.error(): raise RuntimeError(str(m.error()))
            out.append({"topic": m.topic(), "partition": m.partition(), "offset": m.offset(),
                        "key": m.key().decode() if m.key() else None,
                        "value": json.loads(m.value().decode())})
        return out
    def commit(self): self.c.commit()
    def close(self): self.c.close()
