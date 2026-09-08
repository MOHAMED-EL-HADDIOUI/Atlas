"""Local execution: DuckDB bronze->silver->gold with quarantine + reconciliation. Idempotent via run_id."""
from __future__ import annotations
import os
import duckdb
from services.quality.rules import eval_rule
def run_medallion(source_path, warehouse="warehouse", run_id="run_local", quality_rules=None):
    os.makedirs(f"{warehouse}/bronze", exist_ok=True); os.makedirs(f"{warehouse}/silver", exist_ok=True)
    os.makedirs(f"{warehouse}/gold", exist_ok=True); os.makedirs(f"{warehouse}/quarantine", exist_ok=True)
    con = duckdb.connect()
    ext = os.path.splitext(source_path)[1].lower()
    if ext==".csv": con.execute(f"CREATE OR REPLACE TABLE bronze AS SELECT * FROM read_csv('{source_path}', header=true, auto_detect=true)")
    else: con.execute(f"CREATE OR REPLACE TABLE bronze AS SELECT * FROM read_parquet('{source_path}')")
    n_in = con.execute("SELECT count(*) FROM bronze").fetchone()[0]
    # quarantine: rows violating NOT_NULL rules
    bad = None
    import polars as pl
    df = pl.read_csv(source_path, ignore_errors=True) if ext==".csv" else pl.read_parquet(source_path)
    rejected = 0
    results=[]
    for r in (quality_rules or []):
        res = eval_rule(df, r); results.append(res)
        if r.get("type")=="NOT_NULL" and not res["ok"]:
            col=r["column"]; q=df.filter(pl.col(col).is_null())
            bad = q if bad is None else bad.vstack(q)
    if bad is not None and len(bad):
        bad.write_parquet(f"{warehouse}/quarantine/{run_id}.parquet"); rejected=len(bad)
        good = df.join(bad, on=df.columns, how="anti") if len(df.columns) else df
        good.write_parquet(f"{warehouse}/silver/{run_id}.parquet")
        n_out=len(good)
    else:
        df.write_parquet(f"{warehouse}/silver/{run_id}.parquet"); n_out=len(df)
    con.execute(f"COPY (SELECT * FROM read_parquet('{warehouse}/silver/{run_id}.parquet')) TO '{warehouse}/gold/{run_id}.parquet'")
    rec={"input":n_in,"output":n_out,"rejected":rejected,"quarantined":rejected,
         "explained": n_in-n_out==rejected, "difference": n_in-n_out}
    return {"run_id":run_id,"reconciliation":rec,"quality":results,
            "artifacts":{"silver":f"{warehouse}/silver/{run_id}.parquet","gold":f"{warehouse}/gold/{run_id}.parquet"}}
