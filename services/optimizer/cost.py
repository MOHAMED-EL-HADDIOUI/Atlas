"""Cost estimator + recommendations with measurable evidence."""
def estimate(rows, cols=10, engine="duckdb"):
    mb = rows*cols*8/1e6
    unit = {"duckdb":0.001,"spark":0.02,"flink":0.03,"trino":0.005}[engine]
    return {"rows":rows,"mb":round(mb,2),"engine":engine,"cost_units":round(mb*unit,4),
            "fixes":["predicate pushdown","projection pruning","partition pruning","incremental"]}
def recommend(profile, engine="duckdb"):
    recs=[]
    if profile.get("duplicate_ratio",0)>0.02: recs.append({"text":"deduplicate before join","evidence":profile["duplicate_ratio"]})
    if profile.get("column_count",0)>50: recs.append({"text":"projection pruning: select needed columns","evidence":profile["column_count"]})
    return recs
def health_scores(quality_overall=1.0, freshness=1.0, schema_stable=1.0, success_rate=1.0):
    ds = round(100*(0.4*quality_overall+0.25*freshness+0.2*schema_stable+0.15*success_rate),1)
    return {"dataset_health":ds}
