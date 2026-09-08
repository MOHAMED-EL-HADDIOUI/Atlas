"""SQLite connector: real, file-based. Test, discover tables, read via DuckDB/Polars."""
from __future__ import annotations
import sqlite3
class SQLiteConnector:
    def __init__(self, path): self.path = path
    def test_connection(self):
        c = sqlite3.connect(self.path); c.execute("SELECT 1"); c.close(); return {"ok": True}
    def discover(self):
        c = sqlite3.connect(self.path)
        rows = c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall(); c.close()
        return [{"name": r[0], "kind": "table"} for r in rows]
    def read(self, table, limit=1000):
        import polars as pl
        c = sqlite3.connect(self.path)
        cur = c.execute(f'SELECT * FROM "{table}" LIMIT {int(limit)}')
        cols = [d[0] for d in cur.description]; rows = cur.fetchall(); c.close()
        return pl.DataFrame(rows, schema=cols, orient="row")
