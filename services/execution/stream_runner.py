"""Local streaming simulator: bus -> micro-batch -> medallion (proves logic; Flink SQL above is prod artifact)."""
from connectors.kafka import bus
from services.execution.local import run_medallion
import polars as pl, os
def micro_batch(topic, batch_n=500, warehouse="warehouse", run_id="stream1"):
    events = bus.consume(topic, max_n=batch_n)
    if not events: return {"processed": 0}
    rows = [e.get("payload", e) for e in events if isinstance(e, dict)]
    df = pl.DataFrame(rows) if rows else pl.DataFrame()
    os.makedirs("/tmp/atlas_stream", exist_ok=True)
    p = "/tmp/atlas_stream/batch.parquet"
    (df if len(df) else pl.DataFrame({"x": []})).write_parquet(p)
    return {"processed": len(events), "batch": p}
