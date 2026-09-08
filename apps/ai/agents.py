"""8 specialized agents. Each: OBSERVE profile/stats -> REASON -> PLAN artifact -> never execute directly."""
from __future__ import annotations
def discovery_agent(schemas): return {"datasets": len(schemas), "relationships": "fk hints from *_id columns"}
def profiling_agent(profile):
    sus = [c["name"] for c in profile.get("columns", []) if c.get("null_ratio", 0) > 0.1]
    return {"suspicious_fields": sus}
def quality_agent(profile):
    from services.quality.rules import suggest_rules
    return {"suggested_rules": suggest_rules(profile)}
def schema_agent(diff, lineage):
    return {"impact": lineage, "strategy": "expand-contract-migrate" if diff.get("breaking") else "none"}
def transformation_agent(profile, target="silver"):
    return {"plan_id": "plan_" + str(abs(hash(str(profile))) % 99999), "actions": ["dedupe", "normalize_dates"],
            "expected_schema": [c["name"] for c in profile.get("columns", [])], "target": target}
def architect_agent(stats):
    from services.pipeline.engine_advisor import advise
    return advise(rows=stats.get("rows"), streaming=stats.get("streaming", False))
def optimizer_agent(profile):
    from services.optimizer.cost import recommend
    return recommend(profile)
def incident_agent(logs, lineage):
    return {"root_cause": "see failing step + recent schema change", "recovery": "rollback to last snapshot",
            "evidence": {"logs_tail": logs[-3:] if logs else [], "lineage": lineage}}
