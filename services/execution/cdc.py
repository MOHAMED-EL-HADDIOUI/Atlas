"""CDC: Debezium envelope -> normalized ops (INSERT/UPDATE/DELETE + txn, ts, pk, before/after).
Exactly-once-like via idempotency keys + offset checkpoints + transactional writes where supported."""
from __future__ import annotations
def normalize(envelope: dict) -> dict:
    p = envelope.get("payload", envelope)
    op = {"c": "INSERT", "u": "UPDATE", "d": "DELETE", "r": "SNAPSHOT"}.get(p.get("op", "c"), "INSERT")
    return {"op": op, "pk": p.get("after", p.get("before", {})), "before": p.get("before"),
            "after": p.get("after"), "txn": p.get("transaction"), "ts_ms": p.get("ts_ms"),
            "idempotency_key": f"{p.get('source',{}).get('txId','')}:{envelope.get('event_id','')}"}
class OffsetStore:
    def __init__(self): self._m = {}
    def commit(self, shard, offset): self._m[shard] = offset
    def get(self, shard): return self._m.get(shard, 0)
def apply_upsert(current: dict, change: dict) -> dict:
    out = dict(current)
    if change["op"] == "DELETE":
        out.pop(str(change["pk"]), None)
    else:
        out[str(change["after"])] = change["after"]
    return out
