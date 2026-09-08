"""Incremental strategies: CDC > timestamp > monotonic ID > full snapshot. Explainable."""
def choose(has_cdc=False, ts_col=None, id_col=None):
    if has_cdc: return {"mode": "cdc", "reason": "CDC available"}
    if ts_col: return {"mode": "incremental", "watermark": ts_col, "reason": f"timestamp {ts_col}"}
    if id_col: return {"mode": "incremental", "watermark": id_col, "reason": f"monotonic {id_col}"}
    return {"mode": "full", "reason": "no watermark; snapshot"}
MERGE = "MERGE INTO silver USING bronze ON bronze.id=silver.id WHEN MATCHED THEN UPDATE WHEN NOT MATCHED THEN INSERT"
