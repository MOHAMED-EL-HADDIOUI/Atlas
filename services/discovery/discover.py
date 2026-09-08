"""Discovery: enumerate datasets from a connection without moving data."""
from __future__ import annotations
import os
from connectors.files.reader import discover_files
def discover_local(root):
    return [{"id": p, "name": os.path.basename(p), "kind": "file", "path": p} for p in discover_files(root)]
def plan_ingestion(dataset, profile_hint="small"):
    # explainable strategy selection (spec §30)
    if dataset.get("cdc"): return {"mode":"cdc","reason":"CDC available"}
    if dataset.get("ts_col"): return {"mode":"incremental","reason":f"timestamp {dataset['ts_col']} available"}
    if dataset.get("id_col"): return {"mode":"incremental","reason":f"monotonic id {dataset['id_col']}"}
    return {"mode":"full","reason":"no watermark; snapshot required"}
