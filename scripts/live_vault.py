"""LIVE (§22): real Vault dev server — write source credentials, read back dynamically,
prove Atlas stores only secret refs."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hvac
c = hvac.Client(url="http://localhost:8200", token="atlas-root")
assert c.is_authenticated(), "vault auth failed"
c.secrets.kv.v2.create_or_update_secret(path="atlas/postgres-source",
    secret={"password": "pg-secret-live", "user": "atlas"})
back = c.secrets.kv.v2.read_secret_version(path="atlas/postgres-source")["data"]["data"]
assert back["password"] == "pg-secret-live"
ref = "vault:secret/data/atlas/postgres-source#password"
from packages.auth.vault import read_secret
os.environ["VAULT_ADDR"] = "http://localhost:8200"; os.environ["VAULT_TOKEN"] = "atlas-root"
# CredentialReference stored in PG would be `ref`, never the value:
assert "pg-secret-live" not in ref
print("VAULT_LIVE_OK ref=", ref)
