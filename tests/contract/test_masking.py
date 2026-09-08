from services.discovery.masking import mask, hash_v, tokenize
from services.execution.quarantine import save
import polars as pl
def test_mask():
    assert mask("john@example.com").endswith("@example.com")
    assert hash_v("a") != hash_v("b") and tokenize("x", {}).startswith("tok_")
def test_quar(tmp_path):
    df = pl.DataFrame({"a": [1]})
    p = save(df, ["bad"], warehouse=str(tmp_path), run_id="q1")
    assert p.endswith("q1.parquet")
