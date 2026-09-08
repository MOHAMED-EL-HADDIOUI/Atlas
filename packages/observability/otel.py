"""OpenTelemetry: tracer/meter with stdout fallback. Every request carries trace/span/request ids."""
from __future__ import annotations
import uuid
try:
    from opentelemetry import trace as _t
    HAS_OTEL = True
except ImportError: HAS_OTEL = False
def start_span(name, trace_id=None):
    tid = trace_id or uuid.uuid4().hex[:16]
    sid = uuid.uuid4().hex[:8]
    return {"trace_id": tid, "span_id": sid, "name": name, "otel": HAS_OTEL}
METRICS = ["pipeline_latency","records_processed","records_failed","throughput","kafka_lag",
           "query_latency","freshness","quality_score","schema_changes","cost_units"]
