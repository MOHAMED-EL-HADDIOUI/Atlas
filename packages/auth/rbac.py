"""RBAC: ADMIN/DATA_ENGINEER/DATA_ANALYST/VIEWER/OPERATOR."""
ROLES = ["ADMIN","DATA_ENGINEER","DATA_ANALYST","VIEWER","OPERATOR"]
PERMS = {
  "ADMIN": {"*"},
  "DATA_ENGINEER": {"connections.*","pipelines.*","datasets.read","quality.*","ai.propose"},
  "DATA_ANALYST": {"datasets.read","pipelines.read","ai.ask"},
  "VIEWER": {"datasets.read","pipelines.read"},
  "OPERATOR": {"pipelines.run","pipelines.pause","pipelines.resume","incidents.read"},
}
def can(role, action):
    p = PERMS.get(role, set())
    return "*" in p or action in p or any(a.endswith(".*") and action.startswith(a[:-2]) for a in p)
