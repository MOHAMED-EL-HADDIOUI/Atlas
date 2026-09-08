import time
import polars as pl
from services.profiler.profiler import profile_frame
def test_perf():
    df = pl.DataFrame({"a": list(range(20000)), "b": ["x@y.z"] * 20000})
    t = time.time(); profile_frame(df); assert time.time() - t < 10
