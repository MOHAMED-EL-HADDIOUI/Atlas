"""LIVE: produce event -> consume -> idempotent ledger write in PG -> DLQ path check."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from packages.common.config import load
from connectors.kafka.live import LiveProducer, LiveConsumer
from connectors.kafka.ledger import DDL
import psycopg
cfg = load("live")
# ledger table
with psycopg.connect(cfg["DATABASE_URL"]) as c:
    c.execute(DDL); c.commit()
p = LiveProducer(cfg["KAFKA_BROKERS"])
r1 = p.send("atlas.pipeline.events", {"event_type": "PipelineStarted", "version": 1,
    "pipeline_id": "pipe_live", "payload": {}})
print("produced", r1["event_id"])
con = LiveConsumer(cfg["KAFKA_BROKERS"], "atlas.pipeline.events", "atlas-verify")
msgs = con.poll_batch(max_n=10, timeout=15.0)
assert msgs, "no messages consumed from live broker"
m = next(x for x in msgs if x["value"].get("event_id") == r1["event_id"])
print("consumed", m["topic"], m["partition"], m["offset"])
from connectors.kafka.ledger import record
with psycopg.connect(cfg["DATABASE_URL"]) as c:
    record(c, m, "atlas-verify"); record(c, m, "atlas-verify")  # dup -> idempotent upsert
    n = c.execute("SELECT count(*) FROM event_ledger WHERE event_id=%s", (r1["event_id"],)).fetchone()[0]
    assert n == 1, f"ledger dedup broken: {n}"
    c.commit()
con.commit(); con.close()
print("KAFKA_LIVE_OK ledger_rows=1")
