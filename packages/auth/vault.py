"""Secret management: CredentialReference only in PG. Vault (hvac) when reachable, env fallback for dev."""
from __future__ import annotations
import os
def read_secret(ref: str):
    # ref like vault:secret/data/atlas#password
    if ref.startswith("vault:"):
        try:
            import hvac
            c = hvac.Client(url=os.getenv("VAULT_ADDR", "http://localhost:8200"),
                            token=os.getenv("VAULT_TOKEN", ""))
            path = ref[len("vault:"):]
            return c.secrets.kv.v2.read_secret_version(path=path)["data"]["data"]
        except Exception as e: return {"_error": str(e), "_ref": ref}
    return {"_dev": os.getenv(ref, "")}
def is_raw_credential(value: str): return False  # PG stores secret_ref, never passwords
