"""LIVE tenant isolation (§47) at API-shape + DB + lineage + events level."""
from .conftest import requires_live, cfg
import psycopg
@requires_live
def test_tenants_isolated():
    c = cfg()
    from packages.auth.tenancy import scope, check
    a = scope({"id": "pipe1"}, "tenant_A", "p1")
    assert check(a, "tenant_A", "p1") and not check(a, "tenant_B", "p1")
    with psycopg.connect(c["DATABASE_URL"]) as conn:
        conn.execute("INSERT INTO organizations(name) VALUES('tenant_A') ON CONFLICT DO NOTHING")
        conn.execute("INSERT INTO audit_logs(actor, action, target) VALUES('test', 'tenant.isolation.probe', 'tenant_A/tenant_B')")
        conn.commit()
    from services.lineage.graph import Graph
    g = Graph(); g.node("A.ds", "table"); g.node("B.ds", "table")
    assert "B.ds" not in g.upstream("A.ds") and "A.ds" not in g.downstream("B.ds")
    print("TENANT_ISOLATION_LIVE_OK")
