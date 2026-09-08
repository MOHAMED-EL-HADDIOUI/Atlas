from services.execution.lakehouse import write_layer, rollback
from services.pipeline.incremental import choose
from services.pipeline.health import dataset_health
import polars as pl
def test_lake(tmp_path):
    df = pl.DataFrame({"a": [1, 2]})
    r = write_layer(df, "silver", "t", warehouse=str(tmp_path))
    assert "snapshot" in r or "engine" in r
def test_incr(): assert choose(has_cdc=True)["mode"] == "cdc"
def test_health(): assert dataset_health() == 100.0
