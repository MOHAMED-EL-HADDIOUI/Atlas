"""Generic JDBC/ODBC bridge config: JayDeBeApi when JVM present, else documents URL contract."""
from __future__ import annotations
def connect_info(url, driver, user=""):
    return {"url": url, "driver": driver, "user": user, "note": "install JayDeBeApi + driver jar for live use"}
SUPPORTED = ["postgresql", "mysql", "sqlserver", "oracle", "clickhouse"]
