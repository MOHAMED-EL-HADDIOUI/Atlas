"""Alerting: email/webhook/Slack/PagerDuty-compatible + dedup (no alert storms)."""
from __future__ import annotations
import time, hashlib
_seen = {}
KINDS = ["pipeline failure","quality failure","schema breaking change","freshness violation",
         "anomaly detected","cost increase","Kafka lag"]
def should_send(kind, key, window_s=3600):
    h = hashlib.md5(f"{kind}:{key}".encode()).hexdigest()
    now = time.time()
    if h in _seen and now - _seen[h] < window_s: return False
    _seen[h] = now; return True
def route(kind):
    if "Pager" in kind or "pipeline failure" in kind: return ["pagerduty","slack"]
    return ["slack","webhook"]
