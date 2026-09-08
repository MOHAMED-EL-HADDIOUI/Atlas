"""Idempotency + watermarks + checkpoints (spec §29)."""
from __future__ import annotations
import sqlite3, os
class CheckpointStore:
    def __init__(self, path="warehouse/_checkpoints.db"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.c = sqlite3.connect(path)
        self.c.execute("CREATE TABLE IF NOT EXISTS ck(run_id TEXT, shard TEXT, offset INT, watermark TEXT, snapshot TEXT, PRIMARY KEY(run_id,shard))")
        self.c.execute("CREATE TABLE IF NOT EXISTS idem(key TEXT PRIMARY KEY, response TEXT)")
    def save(self, run_id, shard, offset, watermark="", snapshot=""):
        self.c.execute("INSERT OR REPLACE INTO ck VALUES(?,?,?,?,?)", (run_id, shard, offset, watermark, snapshot)); self.c.commit()
    def load(self, run_id, shard): return self.c.execute("SELECT offset,watermark,snapshot FROM ck WHERE run_id=? AND shard=?", (run_id, shard)).fetchone()
    def claim(self, key, response=""):
        try: self.c.execute("INSERT INTO idem VALUES(?,?)", (key, response)); self.c.commit(); return True
        except Exception: return False
