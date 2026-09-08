"""Polars lightweight path (delegates to services.profiler)."""
from services.profiler.profiler import profile_frame
def profile(df, sample_rows=100000): return profile_frame(df, sample_rows)
