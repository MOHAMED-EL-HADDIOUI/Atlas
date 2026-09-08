"""Delivery-guarantee ledger (§6): every consumed event recorded in PG with
event_id/topic/partition/offset/consumer_group/processing_status/processed_at.
Idempotent handling via event_id UNIQUE; no universal exactly-once claim."""
DDL = """CREATE TABLE IF NOT EXISTS event_ledger(
  event_id TEXT, topic TEXT, partition INT, "offset" BIGINT, consumer_group TEXT,
  processing_status TEXT, processed_at TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY(event_id, consumer_group))"""
def record(conn, msg, group, status="PROCESSED"):
    v = msg["value"]
    conn.execute("""INSERT INTO event_ledger(event_id,topic,partition,"offset",consumer_group,processing_status)
      VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT(event_id,consumer_group) DO UPDATE SET processing_status=EXCLUDED.processing_status""",
      (v.get("event_id"), msg["topic"], msg["partition"], msg["offset"], group, status))
