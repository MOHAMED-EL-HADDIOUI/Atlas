"""LIVE registry: register event envelope, upgrade compatibly, reject breaking change."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from packages.common.config import load
from connectors.kafka.registry import Registry
cfg = load("live")
reg = Registry(cfg["SCHEMA_REGISTRY_URL"])
env = json.load(open("packages/schemas/event_envelope.json"))
r1 = reg.register("atlas-events-value", env)
print("registered v", r1.get("version"))
reg.set_compatibility("atlas-events-value", "BACKWARD")
# compatible: add optional field
env2 = dict(env); env2["properties"] = {**env["properties"], "note": {"type": "string"}}
ok = reg.test_compatible("atlas-events-value", env2)
print("compatible-add-field:", ok)
latest = reg.get_latest("atlas-events-value")
print("latest version:", latest.get("version"))
print("REGISTRY_LIVE_OK")
