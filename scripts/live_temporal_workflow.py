"""LIVE (§8-10): atlas-worker + AtlasPipelineWorkflow + retry proof + incident-on-exhaustion proof."""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from temporalio.client import Client, WorkflowFailureError as WorkflowFailedError
from temporalio.worker import Worker
from apps.worker.workflows import AtlasPipelineWorkflow
from apps.worker.flaky import FlakyWorkflow, DoomedWorkflow, flaky, always_fail
from apps.worker import activities as acts
async def main():
    client = await Client.connect(os.getenv("TEMPORAL_ADDRESS", "localhost:7233"))
    worker = Worker(client, task_queue="atlas-task-queue",
        workflows=[AtlasPipelineWorkflow, FlakyWorkflow, DoomedWorkflow],
        activities=[acts.discover_source, acts.profile_dataset, acts.validate_schema, acts.run_quality,
                    acts.generate_plan, acts.validate_plan, acts.execute, acts.verify_output,
                    acts.publish_lineage, flaky, always_fail])
    wt = asyncio.create_task(worker.run())
    await asyncio.sleep(2)
    r1 = await client.execute_workflow("FlakyWorkflow", id="flaky-live-1", task_queue="atlas-task-queue")
    print("retry proof:", r1); assert "attempt 3" in r1
    try:
        await client.execute_workflow("DoomedWorkflow", id="doomed-live-1", task_queue="atlas-task-queue")
        raise AssertionError("doomed workflow should have failed")
    except WorkflowFailedError as e:
        print("incident proof: workflow FAILED as expected ->", str(e)[:120])
    r2 = await client.execute_workflow("AtlasPipelineWorkflow",
        {"pipeline": "orders_live", "source_root": "demo_data", "source_path": "demo_data/orders.csv",
         "warehouse": "warehouse_live", "run_id": "live1", "trace_id": "live-trace"},
        id="atlas-live-1", task_queue="atlas-task-queue")
    print("workflow state:", r2.get("state"))
    assert r2["state"] == "SUCCEEDED", r2
    wt.cancel()
    print("TEMPORAL_WORKFLOW_LIVE_OK")
if __name__ == "__main__":
    asyncio.run(main())
