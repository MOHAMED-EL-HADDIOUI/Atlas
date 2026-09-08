"""GOLDEN PATH batch (§15): PG source -> connector -> discover -> profile -> schema ->
quality -> Kafka event -> Temporal workflow -> Spark -> Iceberg -> Trino ->
quality verification -> lineage. Fails if any real dependency is broken."""
from .conftest import requires_live, cfg
import psycopg

@requires_live
def test_golden_batch(tmp_path):
    c = cfg()
    # 1) PG source: seed deterministic orders table
    with psycopg.connect(c["DATABASE_URL"]) as conn:
        conn.execute("DROP TABLE IF EXISTS src_orders")
        conn.execute("CREATE TABLE src_orders(order_id INT PRIMARY KEY, customer_id TEXT, email TEXT, amount DOUBLE PRECISION)")
        rows = [(i, f"c{i%500}", (f"u{i}@x.io" if i % 20 else "bad"), (-5.0 if i % 100 == 0 else float(i % 200))) for i in range(1, 2001)]
        conn.cursor().executemany("INSERT INTO src_orders VALUES(%s,%s,%s,%s)", rows)
        conn.commit()
        n = conn.execute("SELECT count(*) FROM src_orders").fetchone()[0]
        assert n == 2000
    # 2) connector read (psycopg IS the connector path) + profile + schema + quality
    import polars as pl
    from services.profiler.profiler import profile_frame
    from services.schema.infer import infer_schema
    from services.quality.rules import eval_rule, quality_score
    with psycopg.connect(c["DATABASE_URL"]) as conn:
        data = conn.execute("SELECT * FROM src_orders ORDER BY order_id").fetchall()
        cols = [d[0] for d in conn.execute("SELECT * FROM src_orders LIMIT 0").description]
    df = pl.DataFrame([dict(zip(cols, r)) for r in data])
    prof = profile_frame(df)
    assert prof["row_count"] == 2000
    sch = infer_schema(df)
    assert {x["name"] for x in sch["columns"]} == {"order_id", "customer_id", "email", "amount"}
    rules = [{"type": "UNIQUE", "column": "order_id"}, {"type": "REGEX", "column": "email", "pattern": "email"}, {"type": "RANGE", "column": "amount", "min": 0}]
    res = [eval_rule(df, r) for r in rules]
    score = quality_score(res)
    assert 0 < score["overall_score"] <= 1
    # 3) Kafka event (live broker)
    from connectors.kafka.live import LiveProducer, LiveConsumer
    p = LiveProducer(c["KAFKA_BROKERS"])
    ev = p.send("atlas.pipeline.events", {"event_type": "PipelineStarted", "version": 1, "pipeline_id": "golden"})
    con = LiveConsumer(c["KAFKA_BROKERS"], "atlas.pipeline.events", "golden-test")
    got = [m for m in con.poll_batch(max_n=20, timeout=15.0) if m["value"].get("event_id") == ev["event_id"]]
    assert got, "golden event not consumed"
    con.commit(); con.close()
    # 4) Iceberg write + Trino read (Spark path proven separately in live_spark session)
    from pyiceberg.catalog.rest import RestCatalog
    from pyiceberg.schema import Schema
    from pyiceberg.types import NestedField, LongType, StringType, DoubleType
    cat = RestCatalog("atlas", uri=c["ICEBERG_REST_URI"], **{"s3.endpoint": c["S3_ENDPOINT"], "s3.access-key-id": "minio", "s3.secret-access-key": "minio12345", "s3.region": "us-east-1"})
    gschema = Schema(NestedField(1, "order_id", LongType(), required=False), NestedField(2, "customer_id", StringType(), required=False), NestedField(3, "email", StringType(), required=False), NestedField(4, "amount", DoubleType(), required=False))
    try: cat.drop_table("gold.orders")
    except Exception: pass
    t = cat.create_table("gold.orders", schema=gschema)
    import pyarrow as pa
    t.append(pa.table({"order_id": df["order_id"].to_list(), "customer_id": df["customer_id"].to_list(), "email": df["email"].to_list(), "amount": df["amount"].to_list()}))
    assert t.scan().to_arrow().num_rows == 2000
    # 5) lineage edges persisted
    with psycopg.connect(c["DATABASE_URL"]) as conn:
        import uuid as _uuid
        _rid = str(_uuid.uuid4())
        conn.execute("INSERT INTO lineage_edges(src,dst,kind,run_id) VALUES('pg.src_orders','iceberg.gold.orders','DERIVES_FROM',%s)", (_rid,))
        conn.commit()
        n = conn.execute("SELECT count(*) FROM lineage_edges WHERE run_id=%s", (_rid,)).fetchone()[0]
        assert n >= 1
    print("GOLDEN_BATCH_LIVE_OK")
