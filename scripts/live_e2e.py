"""ATLAS E2E (§53): probe every live component, print [PASS]/[FAIL], exit non-zero
on any critical failure. No mocks on this path."""
import sys, os, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from packages.common.config import load
cfg = load("live")
results = []
def check(name, fn, critical=True):
    try:
        detail = fn() or ""
        results.append((name, True, str(detail)[:120]))
    except Exception as e:
        results.append((name, False, str(e)[:160]))
        if critical:
            pass
def http_json(url, timeout=10):
    return json.load(urllib.request.urlopen(url, timeout=timeout))
def pg():
    import psycopg
    with psycopg.connect(cfg["DATABASE_URL"], connect_timeout=8) as c:
        c.execute("SELECT 1")
    return "SELECT 1"
def kafka():
    from connectors.kafka.live import ensure_topics, ALL_TOPICS
    r = ensure_topics(cfg["KAFKA_BROKERS"])
    assert set(r["created"] + r["existing"]) == set(ALL_TOPICS)
    return f"{len(ALL_TOPICS)} topics"
def registry():
    d = http_json(cfg["SCHEMA_REGISTRY_URL"] + "/subjects", timeout=10)
    assert isinstance(d, list)
    return f"{len(d)} subjects"
def temporal():
    import asyncio
    from temporalio.client import Client
    from temporalio.api.workflowservice.v1 import ListNamespacesRequest
    async def go():
        client = await Client.connect(cfg["TEMPORAL_ADDRESS"])
        resp = await client.workflow_service.list_namespaces(ListNamespacesRequest())
        return [n.namespace_info.name for n in resp.namespaces]
    ns = asyncio.run(go())
    assert "default" in ns
    return ",".join(ns)
def spark():
    d = http_json("http://localhost:8085/json/", timeout=10)
    n = d.get("aliveworkers", 0)
    assert d.get("status") == "ALIVE" and n >= 1, "no spark workers"
    return f"workers={n}"
def flink():
    d = http_json("http://localhost:8083/v1/jobs/overview", timeout=10)
    return f"{len(d['jobs'])} jobs"
def minio():
    import boto3
    s3 = boto3.client("s3", endpoint_url=cfg["S3_ENDPOINT"], aws_access_key_id="minio", aws_secret_access_key="minio12345")
    names = sorted(b["Name"] for b in s3.list_buckets()["Buckets"])
    assert "atlas-warehouse" in names
    return ",".join(names)
def iceberg():
    from pyiceberg.catalog.rest import RestCatalog
    cat = RestCatalog("atlas", uri=cfg["ICEBERG_REST_URI"])
    ns = [n[0] if isinstance(n, tuple) else n for n in cat.list_namespaces()]
    assert "bronze" in ns
    return f"namespaces={ns}"
def trino():
    import trino as tr
    conn = tr.dbapi.connect(host="localhost", port=8084, user="atlas", catalog="iceberg", schema="bronze")
    cur = conn.cursor(); cur.execute("SELECT count(*) FROM orders")
    return f"bronze.orders={cur.fetchall()}"
def vault():
    import hvac
    c = hvac.Client(url=cfg["VAULT_ADDR"], token=os.getenv("VAULT_TOKEN", "atlas-root"))
    assert c.is_authenticated()
    return "authenticated"
def oidc():
    d = http_json(cfg["OIDC_ISSUER"] + "/.well-known/openid-configuration", timeout=10)
    assert "authorization_endpoint" in d
    return d["issuer"]
def api():
    d = http_json("http://localhost:8080/health", timeout=10)
    assert d.get("status") == "ok"
    return "ok"
def ui():
    urllib.request.urlopen("http://localhost:3000", timeout=10).read(64)
    return "serves"
checks = [("PostgreSQL", pg), ("Kafka", kafka), ("Schema Registry", registry),
          ("Temporal", temporal), ("Spark", spark), ("Flink", flink), ("MinIO", minio),
          ("Iceberg", iceberg), ("Trino", trino), ("Vault", vault), ("OIDC", oidc),
          ("API", api), ("UI", ui)]
print("ATLAS E2E TEST")
print()
failed = 0
for name, fn in checks:
    check(name, fn)
for name, ok, detail in results:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" ({detail})" if detail else ""))
    if not ok:
        failed += 1
sys.exit(1 if failed else 0)
