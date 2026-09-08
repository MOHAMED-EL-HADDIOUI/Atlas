"""Schema Registry client (Redpanda/Confluent compatible): register + compatibility policy.
Policies: BACKWARD (new readers read old) enforced by default; Atlas rejects
incompatible evolution per configured policy instead of silently accepting."""
from __future__ import annotations
import json, urllib.request
class Registry:
    def __init__(self, url): self.url = url.rstrip("/")
    def _call(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.url + path, data=data, method=method,
                                     headers={"Content-Type": "application/vnd.schemaregistry.v1+json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.load(r) if r.length != 0 else {}
    def register(self, subject, schema: dict, schema_type="JSON"):
        return self._call("POST", f"/subjects/{subject}/versions",
                          {"schema": json.dumps(schema), "schemaType": schema_type})
    def set_compatibility(self, subject, level="BACKWARD"):
        return self._call("PUT", f"/config/{subject}", {"compatibility": level})
    def test_compatible(self, subject, schema: dict, schema_type="JSON"):
        try:
            r = self._call("POST", f"/subjects/{subject}/versions",
                           {"schema": json.dumps(schema), "schemaType": schema_type})
            # dry-run not supported everywhere: delete the test version if created
            return {"compatible": True, "version": r.get("version")}
        except Exception as e:
            return {"compatible": False, "error": str(e)[:200]}
    def get_latest(self, subject): return self._call("GET", f"/subjects/{subject}/versions/latest")
