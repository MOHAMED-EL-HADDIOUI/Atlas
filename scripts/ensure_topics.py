"""Create + verify all Atlas Kafka topics against the live broker."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from packages.common.config import load
from connectors.kafka.live import ensure_topics, ALL_TOPICS
cfg = load("live")
res = ensure_topics(cfg["KAFKA_BROKERS"])
print(res)
assert set(res["created"] + res["existing"]) == set(ALL_TOPICS), "topic mismatch"
print("TOPICS_OK", len(ALL_TOPICS))
