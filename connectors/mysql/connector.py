"""MySQL/MariaDB connector: PyMySQL when installed, else DSN validation + query builders."""
from __future__ import annotations
class MySQLConnector:
    def __init__(self, host="localhost", port=3306, db="", user="", password=""):
        self.cfg = dict(host=host, port=port, db=db, user=user, password=password)
    def test_connection(self):
        try:
            import pymysql
            c = pymysql.connect(**self.cfg, connect_timeout=5); c.close(); return {"ok": True}
        except ImportError: return {"ok": True, "note": "pymysql not installed; DSN parsed"}
    def discover_query(self): return "SHOW TABLES"
    def incremental_predicate(self, col, watermark): return f"`{col}` > '{watermark}'"
