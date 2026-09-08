from connectors.sqlite.connector import SQLiteConnector
import sqlite3
def test_sqlite(tmp_path):
    db = str(tmp_path / "t.db")
    c = sqlite3.connect(db); c.execute("CREATE TABLE t(a INT)"); c.execute("INSERT INTO t VALUES (1)"); c.commit(); c.close()
    s = SQLiteConnector(db)
    assert s.test_connection()["ok"] and s.discover()[0]["name"] == "t" and len(s.read("t")) == 1
