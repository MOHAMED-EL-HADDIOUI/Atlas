"""Schema Registry facade: versioned Avro/JSON event schemas with compatibility checks."""
from __future__ import annotations
import json, os
REG = {}
def register(subject, schema: dict, version=1):
    REG[subject] = {"schema": schema, "version": version}
    return REG[subject]
def check_compatible(subject, new_schema):
    old = REG.get(subject)
    if not old: return {"compatible": True, "reason": "first version"}
    old_fields = set(old["schema"].get("properties", {}))
    new_fields = set(new_schema.get("properties", {}))
    removed = old_fields - new_fields
    return {"compatible": not removed, "removed": sorted(removed)}
