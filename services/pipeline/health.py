"""Dataset + pipeline health scores (explainable formulas)."""
def dataset_health(quality=1.0, freshness=1.0, schema_stable=1.0, volume_stable=1.0, lineage_ok=1.0, reliability=1.0, contract_ok=1.0):
    s = 0.3*quality+0.15*freshness+0.15*schema_stable+0.1*volume_stable+0.1*lineage_ok+0.1*reliability+0.1*contract_ok
    return round(100*s, 1)
def pipeline_health(success_rate=1.0, latency_ok=1.0, freshness=1.0, quality=1.0, incident_free=1.0, cost_ok=1.0):
    s = 0.3*success_rate+0.15*latency_ok+0.15*freshness+0.2*quality+0.1*incident_free+0.1*cost_ok
    return round(100*s, 1)
