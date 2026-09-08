"""ClickHouse connector: HTTP interface (no driver needed for basic ops)."""
from __future__ import annotations
import urllib.request, urllib.parse
class ClickHouseConnector:
    def __init__(self, host="localhost", port=8123, db="default", user="default", password=""):
        self.base = f"http://{host}:{port}"; self.db = db; self.user = user; self.password = password
    def _q(self, sql):
        data = urllib.parse.urlencode({"query": sql, "database": self.db}).encode()
        req = urllib.request.Request(self.base, data=data)
        if self.user: req.add_header("X-ClickHouse-User", self.user)
        if self.password: req.add_header("X-ClickHouse-Key", self.password)
        with urllib.request.urlopen(req, timeout=30) as r: return r.read().decode()
    def test_connection(self): return {"ok": "Ok." in self._q("SELECT 1")}
    def discover(self):
        out = self._q("SELECT name FROM system.tables WHERE database=currentDatabase()")
        return [{"name": l.strip(), "kind": "table"} for l in out.splitlines() if l.strip()]
