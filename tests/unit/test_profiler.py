from services.profiler.profiler import profile_frame
import polars as pl
def test_profile_basic():
    df=pl.DataFrame({"a":[1,2,None],"b":["x@y.z","bad","x@y.z"]})
    p=profile_frame(df)
    assert p["row_count"]==3
    assert any(c["name"]=="a" and c["null_count"]==1 for c in p["columns"])
