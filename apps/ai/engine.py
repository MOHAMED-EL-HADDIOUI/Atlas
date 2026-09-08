"""Atlas AI Engine: Agent -> Tool Interface -> Policy -> Validation -> Execution.
LLM proposes ONLY; deterministic gates decide. Every recommendation has evidence."""
from __future__ import annotations
AGENTS=["discovery","profiling","quality","schema","transformation","architect","optimizer","incident"]
def propose(action, evidence, confidence=0.5):
    return {"recommendation":action,"reason":"derived from profile statistics",
      "evidence":evidence,"confidence":confidence,"affected_datasets":evidence.get("datasets",[]),
      "potential_risks":["unvalidated if gates skipped"],"proposed_action":action,
      "rollback_strategy":"restore previous pipeline version"}
def gated_execute(proposal, validators, policy_ok=True):
    """validators: list of callables returning (ok, msg)."""
    for v in validators:
        ok,msg=v(proposal)
        if not ok: return {"executed":False,"blocked_by":msg}
    if not policy_ok: return {"executed":False,"blocked_by":"policy denied; human approval required"}
    return {"executed":True}
def explain_incident(profile_before, profile_after, lineage_impact):
    out={"finding":"","evidence":{},"impact":lineage_impact,"recommended_action":""}
    for c in profile_after.get("columns",[]):
        b=next((x for x in profile_before.get("columns",[]) if x["name"]==c["name"]),None)
        if b and c["null_ratio"]-b["null_ratio"]>0.05:
            out["finding"]=f"{c['name']} null rate {b['null_ratio']*100:.1f}% -> {c['null_ratio']*100:.1f}%"
            out["evidence"]={"column":c["name"],"before":b["null_ratio"],"after":c["null_ratio"]}
            out["recommended_action"]="Investigate source ingestion."
    return out
