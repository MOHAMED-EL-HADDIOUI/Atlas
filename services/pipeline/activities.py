"""Temporal activities: one function per durable step; retries via Temporal, checkpoints in PG."""
from services.profiler.profiler import profile_path
from services.execution.local import run_medallion
def discover_source(conn): return {"datasets": [conn]}
def profile_dataset(path): return profile_path(path)
def validate_schema(diff): return {"breaking": diff.get("breaking", False)}
def execute_pipeline(spec_path, source): return run_medallion(source, run_id="temporal")
def verify_output(rec): return {"verified": rec.get("explained", False)}
ACTIVITIES = [discover_source, profile_dataset, validate_schema, execute_pipeline, verify_output]
