"""Policy engine: destructive/schema-breaking/PII/full-reload need approval; low-risk auto allowed."""
from __future__ import annotations
NEED_APPROVAL = {"destructive_operation","schema_breaking_change","pii_transformation","full_reload"}
AUTO_ALLOWED = {"retry_failed_task","compact_small_files","refresh_metadata"}
def decision(action, is_prod=True):
    if action in NEED_APPROVAL and is_prod: return {"allowed": False, "approval": "human"}
    if action in AUTO_ALLOWED: return {"allowed": True, "approval": "automatic"}
    return {"allowed": True, "approval": "automatic"}
def validate_plan(plan: dict, is_prod=True):
    gates = []
    for a in plan.get("actions", []):
        d = decision(a.get("kind",""), is_prod)
        if not d["allowed"]: gates.append({"action": a, "requires": d["approval"]})
    return {"approved": not gates, "gates": gates}
