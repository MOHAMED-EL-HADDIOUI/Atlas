"""Webhook ingestion: tiny receiver buffers events onto the bus (HMAC verification hook)."""
from __future__ import annotations
import hmac, hashlib, json
from connectors.kafka import bus
def verify(secret, body: bytes, sig: str):
    expect = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expect, sig or "")
def ingest(topic, event: dict):
    event.setdefault("event_type", "WebhookReceived"); event.setdefault("version", 1)
    bus.publish(topic, event); return {"ingested": True}
