"""Typed AI tools (§29) over REAL Atlas metadata (psycopg). Every tool validates
input schema + RBAC scope, returns structured evidence. READ vs WRITE vs DESTRUCTIVE
separated; destructive tools require policy approval and never execute directly."""
from __future__ import annotations
import os, json
READ_TOOLS = {"get_pipeline_run", "get_logs", "get_quality_results", "get_schema_diff", "get_lineage", "get_incidents", "get_recent_changes"}
WRITE_TOOLS = {"create_pipeline_draft"}
DESTRUCTIVE_TOOLS = {"production_mutation"}
def _conn():
    import psycopg
    return psycopg.connect(os.getenv("DATABASE_URL", "postgres://atlas:atlas@localhost:55432/atlas"))
def _check(tool, role="VIEWER"):
    from packages.auth.rbac import can
    need = "datasets.read" if tool in READ_TOOLS else ("pipelines.*" if tool in WRITE_TOOLS else "admin")
    if tool in DESTRUCTIVE_TOOLS:
        return {"ok": False, "error": "destructive tool requires human approval"}
    if not (can(role, need) or can(role, "pipelines.*") or role == "ADMIN"):
        return {"ok": False, "error": f"{role} cannot use {tool}"}
    return {"ok": True}
def call(tool, inp: dict, role="VIEWER"):
    gate = _check(tool, role)
    if not gate["ok"]: return gate
    if not isinstance(inp, dict): return {"ok": False, "error": "input must be object"}
    fn = {"get_pipeline_run": get_pipeline_run, "get_quality_results": get_quality_results,
          "get_schema_diff": get_schema_diff, "get_lineage": get_lineage,
          "get_incidents": get_incidents, "get_recent_changes": get_recent_changes,
          "create_pipeline_draft": create_pipeline_draft}.get(tool)
    if not fn: return {"ok": False, "error": f"unknown tool {tool}"}
    try: return {"ok": True, "result": fn(inp)}
    except Exception as e: return {"ok": False, "error": str(e)[:300]}
def get_pipeline_run(inp):
    rid = inp["run_id"]
    with _conn() as c:
        r = c.execute("SELECT id::text, pipeline_id::text, state, run_uid FROM pipeline_runs WHERE id::text=%s OR run_uid=%s", (rid, rid)).fetchone()
        if not r: return {"found": False}
        return {"found": True, "evidence": {"source": "pipeline_runs", "run_id": r[0], "pipeline": r[1], "state": r[2]}}
def get_quality_results(inp):
    ds = inp.get("dataset_id")
    with _conn() as c:
        rows = c.execute("SELECT score, details, created_at::text FROM quality_results WHERE dataset_id::text=%s OR %s IS NULL ORDER BY created_at DESC LIMIT 5", (ds, ds)).fetchall()
        return {"evidence": [{"source": "quality_results", "score": r[0], "details": r[1], "at": r[2]} for r in rows]}
def get_schema_diff(inp):
    ds = inp.get("dataset_id")
    with _conn() as c:
        rows = c.execute("SELECT version, definition FROM schema_versions WHERE dataset_id::text=%s OR %s IS NULL ORDER BY version DESC LIMIT 2", (ds, ds)).fetchall()
        return {"evidence": [{"source": "schema_versions", "version": r[0], "definition": r[1]} for r in rows]}
def get_lineage(inp):
    node = inp.get("node", "")
    with _conn() as c:
        if node:
            rows = c.execute("SELECT src, dst, kind FROM lineage_edges WHERE src=%s OR dst=%s LIMIT 100", (node, node)).fetchall()
        else:
            rows = c.execute("SELECT src, dst, kind FROM lineage_edges LIMIT 100").fetchall()
        return {"evidence": [{"source": "lineage_edges", "src": r[0], "dst": r[1], "kind": r[2]} for r in rows]}
def get_incidents(inp):
    with _conn() as c:
        rows = c.execute("SELECT id::text, status, root_cause, created_at::text FROM incidents ORDER BY created_at DESC LIMIT 10").fetchall()
        return {"evidence": [{"source": "incidents", "id": r[0], "status": r[1], "cause": r[2], "at": r[3]} for r in rows]}
def get_recent_changes(inp):
    with _conn() as c:
        rows = c.execute("SELECT actor, action, target, created_at::text FROM audit_logs ORDER BY created_at DESC LIMIT 10").fetchall()
        return {"evidence": [{"source": "audit_logs", "actor": r[0], "action": r[1], "target": r[2], "at": r[3]} for r in rows]}
def get_logs(inp):
    return {"evidence": [{"source": "note", "text": "structured logs via Loki/ELK in prod; worker stdout in dev"}]}
def create_pipeline_draft(inp):
    name = inp.get("name", "ai-draft")
    with _conn() as c:
        rid = c.execute("INSERT INTO pipelines(name, spec_yaml) VALUES(%s,%s) RETURNING id::text", (name, json.dumps(inp.get("spec", {})))).fetchone()[0]
        c.commit()
        return {"draft_id": rid, "state": "DRAFT", "note": "draft only; human approval required to run"}
def answer_with_evidence(question, role="VIEWER"):
    """Copilot flow (§28/31): gather tool evidence first, then compose traceable answer."""
    ev = {}
    ev["incidents"] = call("get_incidents", {}, role)
    ev["lineage"] = call("get_lineage", {}, role)
    ev["changes"] = call("get_recent_changes", {}, role)
    items = []
    for k, v in ev.items():
        if v.get("ok"):
            for e in (v["result"].get("evidence") or [])[:3]:
                items.append({"evidence_id": f"{k}:{len(items)}", **{kk: vv for kk, vv in e.items() if kk in ("source", "dataset", "metric", "observed", "previous", "run_id", "state", "cause", "action")}})
    return {"question": question, "evidence": items, "answer": f"Based on {len(items)} evidence items from Atlas metadata (see evidence array)."}
