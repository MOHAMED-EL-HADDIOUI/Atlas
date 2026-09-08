from packages.observability.otel import start_span, METRICS
from packages.observability.alerts import route
from packages.auth.vault import read_secret
from services.execution.retention import expired
from services.discovery.embeddings import index, search
from services.lineage.knowledge_graph import KG
from services.pipeline.self_healing import recover
from services.optimizer.auto import auto_apply
def test_misc():
    assert start_span("x")["trace_id"]
    assert "quality_score" in METRICS and route("pipeline failure")
    assert expired("logs", 999) and not expired("audit", 10)
    index("doc", "1", "orders pipeline"); assert search("orders")[0][2] == "1"
    k = KG(); k.add("a", "Dataset"); k.add("b", "Pipeline"); k.link("a", "b", "CONSUMES")
    assert recover("transient timeout")["attempt"] == 1
    assert auto_apply("compact_small_files")["applied"]
