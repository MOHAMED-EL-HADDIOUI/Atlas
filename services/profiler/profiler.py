"""High-performance profiler: dataset + column + string/numeric/temporal analysis. Sampling-first."""
from __future__ import annotations
import re, math
import polars as pl
PATTERNS = {"email": r"^[^@\s]+@[^@\s]+\.[^@\s]+$", "uuid": r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$",
  "ipv4": r"^\d{1,3}(\.\d{1,3}){3}$", "url": r"^https?://", "phone": r"^\+?[\d\s\-()]{7,}$"}
def _match_ratio(vals, rx):
    rx=re.compile(rx); n=len(vals)
    if not n: return 0.0
    return sum(1 for v in vals if isinstance(v,str) and rx.search(v))/n
def profile_frame(df: pl.DataFrame, sample_rows=100000) -> dict:
    if len(df) > sample_rows: df = df.sample(min(sample_rows, len(df)), seed=7)
    n, m = df.height, df.width
    cols = []
    for c in df.columns:
        s = df[c]; nulls = s.null_count(); nn = n or 1
        try: distinct = s.n_unique()
        except Exception: distinct = None
        cd = {"name": c, "dtype": str(s.dtype), "nullable": nulls>0, "null_count": nulls,
              "null_ratio": round(nulls/nn,4), "distinct_count": distinct,
              "unique_ratio": round((distinct or 0)/nn,4) if distinct is not None else None}
        if s.dtype.is_numeric():
            try:
                cd.update({"min": s.min(), "max": s.max(), "mean": s.mean(), "std": s.std(),
                  "median": s.median(), "neg_ratio": round((s<0).sum()/nn,4), "zero_ratio": round((s==0).sum()/nn,4)})
                q = s.quantile([0.25,0.5,0.75])
                cd["quantiles"]={"p25":q[0],"p50":q[1],"p75":q[2]}
            except Exception: pass
        else:
            vals = [v for v in s.drop_nulls().head(2000).to_list()]
            top = s.drop_nulls().value_counts().head(5)
            try: cd["top_values"]=top.to_dicts()
            except Exception: pass
            for k, rx in PATTERNS.items():
                try: cd[f"pattern_{k}"]=round(_match_ratio(vals, rx),4)
                except Exception: pass
        cols.append(cd)
    dup_ratio = 0.0
    try:
        if n: dup_ratio = round(1 - len(df.unique(maintain_order=False))/n, 4)
    except Exception: pass
    return {"row_count": n, "column_count": m, "duplicate_ratio": dup_ratio,
            "null_ratio": round(sum(c["null_count"] for c in cols)/max(n*m,1),4), "columns": cols}
def profile_path(path, sample_rows=100000):
    from connectors.files.reader import read_frame
    df = read_frame(path)
    prof = profile_frame(df, sample_rows)
    prof["dataset"]=path; return prof
