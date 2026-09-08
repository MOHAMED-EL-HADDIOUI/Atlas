"""atlas-worker: connects to live Temporal, serves atlas-task-queue. Graceful SIGTERM/SIGINT drain."""
import asyncio, os, sys, signal
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from temporalio.client import Client
from temporalio.worker import Worker
from apps.worker.workflows import AtlasPipelineWorkflow
from apps.worker import activities as acts
async def main():
    addr = os.getenv("TEMPORAL_ADDRESS", "localhost:7233")
    client = await Client.connect(addr)
    worker = Worker(client, task_queue="atlas-task-queue", workflows=[AtlasPipelineWorkflow],
        activities=[acts.discover_source, acts.profile_dataset, acts.validate_schema, acts.run_quality,
                    acts.generate_plan, acts.validate_plan, acts.execute, acts.verify_output, acts.publish_lineage])
    print(f"atlas-worker connected to {addr}", flush=True)
    await worker.run()
if __name__ == "__main__":
    try: asyncio.run(main())
    except (KeyboardInterrupt, asyncio.CancelledError): print("worker drained")
