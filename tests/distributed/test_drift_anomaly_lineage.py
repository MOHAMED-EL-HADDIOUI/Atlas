"""LIVE drift (§17) + anomaly (§19) + lineage (§20) + OpenLineage (§21) + contract (§41/42)."""
from .conftest import requires_live, cfg
import psycopg
@requires_live
def test_schema_drift_blocks_pipeline():
    c = cfg()
    import polars as pl
    from services.schema.infer import infer_schema, diff_schemas
    from services.lineage.graph import Graph
    old = infer_schema(pl.DataFrame({"customer_id": [1], "email": ["a"], "amount": [1.0]}))
    new = infer_schema(pl.DataFrame({"customer_id": ["x"], "email": ["a"], "amount": [1.0]}))
    d = diff_schemas(old, new)
    assert d["breaking"] and any(x["type"] == "TYPE_CHANGED" and x["column"] == "customer_id" for x in d["changes"])
    g = Graph()
    for node in ("pg.src_orders", "bronze.orders", "silver.orders", "gold.revenue_daily"):
        g.node(node, "table")
    g.edge("pg.src_orders", "bronze.orders", "PRODUCES", "drift1")
    g.edge("bronze.orders", "silver.orders", "TRANSFORMS", "drift1")
    g.edge("silver.orders", "gold.revenue_daily", "DERIVES_FROM", "drift1")
    impact = g.impact("pg.src_orders")
    assert set(impact["affected"]) == {"bronze.orders", "silver.orders", "gold.revenue_daily"}
    # breaking change must NOT silently continue: policy gate denies
    from packages.auth.policy import decision
    assert not decision("schema_breaking_change")["allowed"]
    with psycopg.connect(c["DATABASE_URL"]) as conn:
        conn.execute("INSERT INTO schema_versions(dataset_id, version, definition) VALUES(NULL, 2, %s)", ('{"drift": true}',))
        conn.execute("INSERT INTO incidents(pipeline_id, status, root_cause) VALUES(NULL, 'OPEN', 'TYPE_CHANGED customer_id INT->STRING')")
        conn.commit()
    print("DRIFT_LIVE_OK")
@requires_live
def test_volume_anomaly_persisted():
    c = cfg()
    from services.anomaly.detectors import volume_anomaly
    r = volume_anomaly([100000] * 14, 1800000)
    assert r["anomaly"] and r["z"] > 3
    with psycopg.connect(c["DATABASE_URL"]) as conn:
        conn.execute("INSERT INTO anomalies(dataset_id, kind, details) VALUES(NULL, 'volume', %s)",
                     (__import__("json").dumps({"baseline": 100000, "observed": 1800000, "z": r["z"], "detector": "zscore", "severity": "HIGH"}),))
        conn.commit()
        got = conn.execute("SELECT details FROM anomalies WHERE kind='volume' ORDER BY created_at DESC LIMIT 1").fetchone()[0]
        assert got["observed"] == 1800000
    print("ANOMALY_LIVE_OK")
@requires_live
def test_openlineage_and_quarantine_contract():
    c = cfg()
    from services.lineage.graph import Graph
    g = Graph()
    g.node("pg.src_orders", "table"); g.node("bronze.orders", "table")
    g.edge("pg.src_orders", "bronze.orders", "PRODUCES", "run_ol")
    ol = g.openlineage("run_ol")
    assert ol["run"]["runId"] == "run_ol" and ol["jobs"][0]["edges"]
    # contract enforcement: BLOCK + quarantine metadata shape
    from services.discovery.contracts import check_contract
    prof = {"columns": [{"name": "customer_id", "null_count": 3}]}
    contract = {"schema": {"customer_id": {"nullable": False}}, "freshness": {"max_delay_minutes": 30}}
    res = check_contract(contract, prof, freshness_min=9999)
    assert not res["ok"] and res["code"] == "DATA_CONTRACT_VIOLATION"
    import polars as pl
    from services.execution.quarantine import save, read
    import tempfile
    wh = tempfile.mkdtemp()
    q = save(pl.DataFrame({"a": [1]}), ["RANGE"], warehouse=wh, run_id="qe2e", dataset="orders", schema_v=2)
    back = read("qe2e", warehouse=wh)
    assert len(back) == 1 and back["error_reason"][0] == "RANGE"
    print("LINEAGE_CONTRACT_QUARANTINE_LIVE_OK")
