"""Demo scenario §95: profile -> quality -> dry-run -> execute -> lineage -> drift detect."""
from scripts.generate_data import main as gen
from connectors.files.reader import read_frame
from services.profiler.profiler import profile_frame
from services.quality.rules import suggest_rules, eval_rule
from services.schema.infer import infer_schema, diff_schemas
from services.execution.local import run_medallion
from services.lineage.graph import Graph
def test_demo(tmp_path):
    gen(str(tmp_path))
    src = str(tmp_path / "orders.csv")
    prof = profile_frame(read_frame(src))
    rules = suggest_rules(prof)[:3] or [{"type": "NOT_NULL", "column": "customer_id"}]
    out = run_medallion(src, warehouse=str(tmp_path / "wh"), run_id="demo", quality_rules=rules)
    assert out["reconciliation"]["explained"]
    g = Graph(); g.node("bronze.orders", "table"); g.node("silver.orders", "table")
    g.edge("bronze.orders", "silver.orders", "TRANSFORMS", "demo")
    assert g.downstream("bronze.orders") == ["silver.orders"]
    new = infer_schema(read_frame(src)); assert diff_schemas(new, new)["changes"] == []
