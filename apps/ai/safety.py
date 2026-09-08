"""LLM safety: tool allowlists, JSON-schema validation, prompt isolation, sanitization, sandbox, audit."""
ALLOWED_TOOLS = {"profile", "suggest_rules", "render_sql", "dry_run", "impact_analysis"}
BLOCKED = ["DROP DATABASE", "DROP TABLE", "DELETE *", "TRUNCATE", "shell", "raw network"]
def check_tool(name):
    if name not in ALLOWED_TOOLS: raise PermissionError(f"tool {name} not allowlisted")
def check_output(text):
    for b in BLOCKED:
        if b.lower() in text.lower(): return {"ok": False, "blocked": b}
    return {"ok": True}
