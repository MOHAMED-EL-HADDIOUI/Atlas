from packages.auth.policy import decision
from packages.auth.rbac import can
def test_gates():
    assert not decision("schema_breaking_change")["allowed"]
    assert can("ADMIN","pipelines.run") and not can("VIEWER","pipelines.run")
