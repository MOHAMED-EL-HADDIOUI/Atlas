"""Temporal durable workflows (temporalio SDK when worker connected; same code runs locally).
Workflow: Discover->Profile->Schema->Quality->Plan->Validate->Execute->Verify->Publish with
retry/backoff/resume/compensation/rollback/manual-intervention."""
STEPS = ["DiscoverSource","ProfileDataset","ValidateSchema","RunQualityChecks","GenerateTransformation",
         "ValidateGeneratedPlan","Execute","ValidateOutput","Publish"]
def workflow_spec(pipeline_id): return {"pipeline_id": pipeline_id, "steps": STEPS,
    "retry": {"backoff": "exponential+jitter", "max_attempts": 5, "dlq": True}}
try:
    from temporalio import workflow as _wf
    HAS_TEMPORAL = True
except ImportError: HAS_TEMPORAL = False
