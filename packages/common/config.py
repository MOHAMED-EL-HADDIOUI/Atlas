"""Startup config validation (§45): fail fast on missing required settings in live/prod mode.
Local-unit mode (ATLAS_MODE=local) allows safe defaults for pure-compute tests."""
from __future__ import annotations
import os
REQUIRED_LIVE = ["DATABASE_URL", "KAFKA_BROKERS", "S3_ENDPOINT"]
REQUIRED_PROD = REQUIRED_LIVE + ["TEMPORAL_ADDRESS", "OIDC_ISSUER"]
DEFAULTS = {
    "DATABASE_URL": "postgres://atlas:atlas@localhost:55432/atlas",
    "KAFKA_BROKERS": "localhost:19092",
    "SCHEMA_REGISTRY_URL": "http://localhost:18082",
    "S3_ENDPOINT": "http://localhost:9100",
    "S3_ACCESS_KEY": "minio", "S3_SECRET_KEY": "minio12345",
    "TEMPORAL_ADDRESS": "localhost:7233",
    "ICEBERG_REST_URI": "http://localhost:8181",
    "TRINO_HOST": "localhost", "TRINO_PORT": "8084",
    "VAULT_ADDR": "http://localhost:8200", "VAULT_TOKEN": "atlas-root",
    "OIDC_ISSUER": "http://localhost:5556/dex",
    "JWT_SECRET": "change-me",
}
def load(mode=None):
    mode = mode or os.getenv("ATLAS_MODE", "local")
    cfg = {**DEFAULTS}
    for k in cfg:
        if os.getenv(k): cfg[k] = os.getenv(k)
    if mode in ("live", "prod"):
        need = REQUIRED_PROD if mode == "prod" else REQUIRED_LIVE
        missing = [k for k in need if not os.getenv(k) and k not in DEFAULTS or not cfg.get(k)]
        missing = [k for k in need if not cfg.get(k)]
        if missing: raise RuntimeError(f"missing required config for mode={mode}: {missing}")
    cfg["ATLAS_MODE"] = mode
    return cfg
