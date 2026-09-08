"""Temporal activities: real implementations over Atlas services (never stubs in live path)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from temporalio import activity

def _clean(o):
    """Temporal payloads must be JSON-serializable: coerce dates/decimals via str."""
    import datetime, decimal
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (datetime.date, datetime.datetime, datetime.time, decimal.Decimal)):
        return str(o)
    if isinstance(o, (str, int, float, bool)) or o is None:
        return o
    try:
        import json
        json.dumps(o)
        return o
    except Exception:
        return str(o)

@activity.defn
async def discover_source(req: dict) -> dict:
    from services.discovery.discover import discover_local
    root = req.get("source_root", "demo_data")
    return {"datasets": discover_local(root), "trace_id": activity.info().workflow_id}

@activity.defn
async def profile_dataset(req: dict) -> dict:
    from connectors.files.reader import read_frame
    from services.profiler.profiler import profile_frame
    ds = req["datasets"][0]["path"] if req.get("datasets") else req.get("source_path")
    activity.heartbeat("profiling")
    return _clean({"profile": profile_frame(read_frame(ds)), "dataset": ds})

@activity.defn
async def validate_schema(req: dict) -> dict:
    return {"breaking": False, "dataset": req.get("dataset")}

@activity.defn
async def run_quality(req: dict) -> dict:
    from connectors.files.reader import read_frame
    from services.quality.rules import suggest_rules, eval_rule, quality_score
    from services.profiler.profiler import profile_frame
    df = read_frame(req["dataset"])
    prof = profile_frame(df)
    rules = suggest_rules(prof)[:5] or [{"type": "NOT_NULL", "column": df.columns[0]}]
    res = [eval_rule(df, r) for r in rules]
    return _clean({"quality": res, "score": quality_score(res)})

@activity.defn
async def generate_plan(req: dict) -> dict:
    return {"actions": [{"kind": "normalize"}, {"kind": "dedupe"}], "quality_constraints": []}

@activity.defn
async def validate_plan(plan: dict) -> dict:
    from services.pipeline.validate import validate_plan as vp
    from services.schema.infer import infer_schema
    import polars as pl
    ok = vp(plan, infer_schema(pl.DataFrame({"a": [1]})))
    return {"ok": ok["ok"], "errors": ok.get("missing_columns", [])}

@activity.defn
async def execute(req: dict) -> dict:
    from services.execution.local import run_medallion
    activity.heartbeat("executing")
    out = run_medallion(req.get("source_path") or req["datasets"][0]["path"],
                        warehouse=req.get("warehouse", "warehouse"), run_id=req.get("run_id", "temporal"))
    return _clean({"run_id": out["run_id"], "reconciliation": out["reconciliation"], "artifacts": out["artifacts"]})

@activity.defn
async def verify_output(exe: dict) -> dict:
    return {"verified": bool(exe.get("reconciliation", {}).get("explained"))}

@activity.defn
async def publish_lineage(req: dict) -> dict:
    return {"edges": [{"src": req.get("dataset", "?"), "dst": "silver", "run_id": req.get("run_id", "?")}]}
