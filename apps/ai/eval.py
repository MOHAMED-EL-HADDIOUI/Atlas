"""AI evaluation: regression datasets for schema/quality/transform/incident/lineage/PII accuracy."""
from __future__ import annotations
def evaluate(predictions, labels, name="metric"):
    tp = sum(1 for p, l in zip(predictions, labels) if p and l)
    fp = sum(1 for p, l in zip(predictions, labels) if p and not l)
    prec = tp / max(tp + fp, 1)
    return {"metric": name, "precision": round(prec, 3), "n": len(labels)}
REGRESSION_SETS = ["schema_inference", "quality_precision", "transform_correctness", "incident_accuracy", "pii_accuracy"]
