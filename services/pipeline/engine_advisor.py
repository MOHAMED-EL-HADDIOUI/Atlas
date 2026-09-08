"""Engine advisor (§82): explainable choice, never blind Spark."""
def advise(rows=None, data_mb=None, latency="batch", streaming=False, state=False, joins="small", complexity="simple"):
    reasons=[]
    if streaming or latency in ("realtime","streaming") or state:
        reasons.append("streaming/stateful -> Flink"); return {"engine":"flink","reasons":reasons}
    if joins=="large" or (rows and rows>5_000_000) or (data_mb and data_mb>2048) or complexity=="heavy":
        reasons.append("large batch/heavy -> Spark"); return {"engine":"spark","reasons":reasons}
    if latency in ("interactive","adhoc"):
        reasons.append("small interactive -> DuckDB/Polars"); return {"engine":"duckdb","reasons":reasons}
    reasons.append("default lightweight -> DuckDB/Polars"); return {"engine":"duckdb","reasons":reasons}
