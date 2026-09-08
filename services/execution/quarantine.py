"""Quarantine store API: original record + error reason + rule + ts + run + dataset + schema version."""
from __future__ import annotations
import os
import polars as pl
def save(df: pl.DataFrame, reasons: list, warehouse="warehouse", run_id="r", dataset="?", schema_v=1):
    os.makedirs(f"{warehouse}/quarantine", exist_ok=True)
    q = df.with_columns(pl.Series("error_reason", reasons)) if len(df) else df
    q = q.with_columns([pl.lit(run_id).alias("pipeline_run"), pl.lit(dataset).alias("dataset"), pl.lit(schema_v).alias("schema_version")])
    p = f"{warehouse}/quarantine/{run_id}.parquet"; q.write_parquet(p); return p
def read(run_id, warehouse="warehouse"):
    import polars as pl
    return pl.read_parquet(f"{warehouse}/quarantine/{run_id}.parquet")
