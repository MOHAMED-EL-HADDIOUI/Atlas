"""In-process event bus mirroring Kafka topics (swap with kafka-python in prod)."""
from __future__ import annotations
from collections import defaultdict, deque
_topics = defaultdict(deque); _dlq = defaultdict(list)
def publish(topic, event: dict): _topics[topic].append(event)
def consume(topic, group="default", max_n=100):
    out=[]
    while _topics[topic] and len(out)<max_n: out.append(_topics[topic].popleft())
    return out
def to_dlq(topic, event, err): _dlq[topic].append({"event":event,"error":str(err)})
def lag(topic): return len(_topics[topic])
