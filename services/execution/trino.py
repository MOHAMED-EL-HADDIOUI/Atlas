"""Trino federated SQL: trino-python-client when configured, else DuckDB federation fallback."""
from __future__ import annotations
import os
def query(sql, catalog="atlas"):
    host = os.getenv("TRINO_HOST")
    if host:
        import trino
        conn = trino.dbapi.connect(host=host, port=int(os.getenv("TRINO_PORT", "8080")),
            user=os.getenv("TRINO_USER", "atlas"), catalog=catalog)
        cur = conn.cursor(); cur.execute(sql); return cur.fetchall()
    import duckdb
    return duckdb.connect().execute(sql).fetchall()
FEDERATION_NOTE = "No dataset copying: Trino queries Iceberg + Postgres via connectors."
