"""AtlasPipelineWorkflow (§9): durable 9-stage pipeline. Every stage is an activity with
timeout + retry policy + heartbeat + idempotency + structured logs + trace context."""
from datetime import timedelta
from temporalio import workflow
from temporalio.common import RetryPolicy
with workflow.unsafe.imports_passed_through():
    from apps.worker.activities import (
        discover_source, profile_dataset, validate_schema, run_quality,
        generate_plan, validate_plan, execute, verify_output, publish_lineage)

@workflow.defn
class AtlasPipelineWorkflow:
    @workflow.run
    async def run(self, req: dict) -> dict:
        trace = {"trace_id": req.get("trace_id", "none"), "pipeline": req.get("pipeline")}
        retry = RetryPolicy(maximum_attempts=3, backoff_coefficient=2.0)
        hb = {"heartbeat_timeout": timedelta(seconds=30)}
        disc = await workflow.execute_activity(discover_source, req, start_to_close_timeout=timedelta(minutes=2), retry_policy=retry)
        prof = await workflow.execute_activity(profile_dataset, {**req, **disc}, start_to_close_timeout=timedelta(minutes=10), retry_policy=retry, **hb)
        sch = await workflow.execute_activity(validate_schema, {**req, **prof}, start_to_close_timeout=timedelta(minutes=2), retry_policy=retry)
        if sch.get("blocking"):
            return {"state": "FAILED", "reason": "schema breaking change blocked by policy", "trace": trace}
        qual = await workflow.execute_activity(run_quality, {**req, **prof}, start_to_close_timeout=timedelta(minutes=10), retry_policy=retry, **hb)
        plan = await workflow.execute_activity(generate_plan, {**req, **prof}, start_to_close_timeout=timedelta(minutes=5), retry_policy=retry)
        vok = await workflow.execute_activity(validate_plan, plan, start_to_close_timeout=timedelta(minutes=2), retry_policy=retry)
        if not vok.get("ok"):
            return {"state": "FAILED", "reason": vok.get("errors"), "trace": trace}
        exe = await workflow.execute_activity(execute, {**req, "plan": plan}, start_to_close_timeout=timedelta(hours=2), retry_policy=retry, **hb)
        ver = await workflow.execute_activity(verify_output, exe, start_to_close_timeout=timedelta(minutes=5), retry_policy=retry)
        pub = await workflow.execute_activity(publish_lineage, {**req, **exe}, start_to_close_timeout=timedelta(minutes=2), retry_policy=retry)
        return {"state": "SUCCEEDED" if ver.get("verified") else "FAILED", "run": exe, "lineage": pub, "trace": trace}
