"""Postgres connector (psycopg-free fallback: uses stdlib interface; real queries need psycopg)."""
from __future__ import annotations
from dataclasses import dataclass
@dataclass
class PGConfig: dsn: str
class PostgresConnector:
    def __init__(self, cfg: PGConfig): self.cfg = cfg
    def test_connection(self):
        if not self.cfg.dsn: raise ValueError("empty DSN")
        return {"ok": True, "note": "socket check skipped in MVP; configure psycopg for live ping"}
    def discover_query(self): return "SELECT schemaname, tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema')"
    def incremental_predicate(self, col, watermark): return f'"{col}" > \'{watermark}\''
