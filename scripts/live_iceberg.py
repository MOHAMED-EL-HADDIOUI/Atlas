"""LIVE (§13): namespaces bronze/silver/gold/quarantine, CREATE/INSERT/schema-evolution/
snapshot/time-travel via pyiceberg REST catalog on MinIO. Snapshot IDs printed as evidence."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pyarrow as pa
from pyiceberg.catalog.rest import RestCatalog
from pyiceberg.schema import Schema
from pyiceberg.types import NestedField, LongType, StringType, DoubleType

cat = RestCatalog("atlas", uri="http://localhost:8181", **{
    "s3.endpoint": "http://localhost:9100", "s3.access-key-id": "minio",
    "s3.secret-access-key": "minio12345", "s3.region": "us-east-1"})

for ns in ("bronze", "silver", "gold", "quarantine"):
    try:
        cat.create_namespace(ns)
    except Exception as e:
        if "exists" not in str(e).lower():
            raise

schema = Schema(
    NestedField(1, "order_id", LongType(), required=False),
    NestedField(2, "customer_id", StringType(), required=False),
    NestedField(3, "amount", DoubleType(), required=False))

for layer in ("bronze", "silver", "gold", "quarantine"):
    try:
        cat.drop_table(f"{layer}.orders")
    except Exception:
        pass
    cat.create_table(f"{layer}.orders", schema=schema)

tbl = cat.load_table("bronze.orders")
df = pa.table({"order_id": [1, 2, 3], "customer_id": ["c1", "c2", "c3"], "amount": [10.0, -5.0, 30.0]})
tbl.append(df)
snap1 = tbl.current_snapshot().snapshot_id
print("snapshot1:", snap1, "rows:", tbl.scan().to_arrow().num_rows)

with tbl.update_schema() as u:
    u.add_column("note", StringType())
tbl.refresh()
df2 = pa.table({"order_id": [4], "customer_id": ["c4"], "amount": [99.0], "note": ["late"]})
tbl.append(df2)
snap2 = tbl.current_snapshot().snapshot_id
print("snapshot2:", snap2, "rows:", tbl.scan().to_arrow().num_rows)

n_old = tbl.scan(snapshot_id=snap1).to_arrow().num_rows
print("time-travel rows @snap1:", n_old)
assert n_old == 3
print("ICEBERG_LIVE_OK")
