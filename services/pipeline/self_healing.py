"""Controlled self-healing: analyze -> plan -> validate -> apply-if-policy -> rerun -> verify. No infinite loops."""
from __future__ import annotations
def recover(failure, attempts=0, max_attempts=2, policy_ok=False):
    if attempts >= max_attempts: return {"action": "manual_intervention", "reason": "retry budget exhausted"}
    plan = {"fix": "retry_failed_task" if "transient" in str(failure) else "rollback_snapshot"}
    if plan["fix"] == "retry_failed_task" or policy_ok:
        return {"action": plan["fix"], "attempt": attempts + 1}
    return {"action": "await_approval", "plan": plan}
