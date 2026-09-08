"""Failure-injection workflow for retry/incident proofs (§10). NOT production logic."""
from datetime import timedelta
from temporalio import workflow, activity
from temporalio.common import RetryPolicy
FAILS = {"n": 0}
@activity.defn(name="flaky_activity")
async def flaky() -> str:
    FAILS["n"] += 1
    if FAILS["n"] < 3: raise RuntimeError(f"forced failure {FAILS['n']}")
    return f"succeeded on attempt {FAILS['n']}"
@workflow.defn(name="FlakyWorkflow")
class FlakyWorkflow:
    @workflow.run
    async def run(self) -> str:
        return await workflow.execute_activity(
            flaky, start_to_close_timeout=timedelta(seconds=30),
            retry_policy=RetryPolicy(maximum_attempts=5))
@activity.defn(name="always_fail")
async def always_fail() -> str:
    raise RuntimeError("permanent failure")
@workflow.defn(name="DoomedWorkflow")
class DoomedWorkflow:
    @workflow.run
    async def run(self) -> str:
        return await workflow.execute_activity(
            always_fail, start_to_close_timeout=timedelta(seconds=10),
            retry_policy=RetryPolicy(maximum_attempts=2))
