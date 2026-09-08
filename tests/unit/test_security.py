from packages.auth.rbac import can
from packages.auth.policy import decision
from packages.auth.tenancy import scope, check
from packages.observability.alerts import should_send
import packages.observability.alerts as A
def test_sec():
    assert can("OPERATOR", "pipelines.run")
    assert decision("full_reload")["approval"] == "human"
    r = scope({}, "o", "p"); assert check(r, "o", "p")
    A._seen.clear(); assert should_send("k", "x", 999) and not should_send("k", "x", 999)
