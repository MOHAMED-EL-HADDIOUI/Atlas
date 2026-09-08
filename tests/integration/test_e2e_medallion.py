from scripts.generate_data import main as gen
from services.execution.local import run_medallion
def test_medallion(tmp_path):
    gen(str(tmp_path))
    out=run_medallion(str(tmp_path/"orders.csv"), warehouse=str(tmp_path/"wh"), run_id="t1",
        quality_rules=[{"type":"NOT_NULL","column":"customer_id"}])
    assert out["reconciliation"]["explained"]
