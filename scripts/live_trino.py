"""Live Trino query over Iceberg REST (bronze.orders)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import trino
conn = trino.dbapi.connect(host="localhost", port=8084, user="atlas", catalog="iceberg", schema="bronze")
cur = conn.cursor()
cur.execute("SELECT count(*) FROM orders")
print("TRINO_LIVE count(bronze.orders) =", cur.fetchall())
cur.execute("SELECT order_id, amount FROM orders ORDER BY order_id")
print("rows:", cur.fetchall())
