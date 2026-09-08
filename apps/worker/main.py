"""Worker: consumes pipeline jobs, runs orchestrator transitions + local execution."""
from services.pipeline.orchestrator import Run, with_retry
from services.execution.local import run_medallion
def handle_job(spec, source_path, rules=None):
    run = Run(spec.get("name","pipeline"))
    for s in ["DISCOVERING","PROFILED","PLANNED","VALIDATING","READY","RUNNING"]:
        run.move(s)
    out = with_retry(lambda: run_medallion(source_path, quality_rules=rules or []))
    run.move("SUCCEEDED")
    return {"state": run.state, "result": out}
if __name__ == "__main__":
    print("atlas-worker ready")
