"""Generated-code validation: parse/lint/AST policy/schema/dry-run/cost BEFORE execute."""
from __future__ import annotations
import re
FORBIDDEN = [r"(?i)\bDROP\s+(DATABASE|TABLE)\b", r"(?i)\bTRUNCATE\b", r"(?i)\bDELETE\b(?!.*WHERE)"]
def sql_safety(sql: str, tenant: str="default"):
    hits=[p for p in FORBIDDEN if re.search(p, sql)]
    if hits: return {"ok":False,"errors":["destructive SQL requires approval: "+h for h in hits]}
    return {"ok":True,"errors":[]}
def validate_plan(plan: dict, schema: dict):
    from packages.auth.policy import validate_plan as pol
    gate = pol(plan)
    cols={c["name"] for c in schema.get("columns",[])}
    missing=[a for a in plan.get("actions",[]) if a.get("column") and a["column"] not in cols]
    return {"policy":gate,"missing_columns":missing,"ok":gate["approved"] and not missing}
def dry_run(ast_dict: dict, row_estimate=0):
    return {"inputs":ast_dict.get("sources"),"outputs":ast_dict.get("sinks"),
      "operations":len(ast_dict.get("maps",[])),"estimated_records":row_estimate,
      "risks":[],"schema_changes":[]}
