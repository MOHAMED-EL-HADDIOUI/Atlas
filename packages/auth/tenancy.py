"""Multi-tenancy: organization -> projects -> env(dev/staging/prod). Every resource scoped."""
from __future__ import annotations
def scope(resource: dict, org: str, project: str, env: str = "dev"):
    return {**resource, "org": org, "project": project, "env": env}
def check(resource: dict, org: str, project: str):
    return resource.get("org") == org and resource.get("project") == project
