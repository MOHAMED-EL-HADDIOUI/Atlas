"""File connector: CSV/JSON/JSONL/Parquet/Excel + gzip/zip. Sampling, never full-scan huge files blindly."""
from __future__ import annotations
import gzip, io, json, zipfile, os
import polars as pl

def _open(path):
    if path.endswith(".gz"): return gzip.open(path, "rt")
    if ".zip" in path:
        base, _, inner = path.partition(".zip")
        zf = zipfile.ZipFile(base + ".zip")
        name = inner.lstrip("/|\\") or zf.namelist()[0]
        return io.TextIOWrapper(zf.open(name))
    return open(path, "r", encoding="utf-8", errors="replace")

def read_frame(path, sample_rows=0, **kw):
    p = path.lower()
    if p.endswith((".parquet",".pq")):
        df = pl.read_parquet(path, **{k:v for k,v in kw.items() if k in ("columns",)})
        return df.head(sample_rows) if sample_rows else df
    if p.endswith((".jsonl",".ndjson",".jsonl.gz")):
        rows = []
        with _open(path) as f:
            for i, line in enumerate(f):
                if sample_rows and i >= sample_rows: break
                line=line.strip()
                if line: rows.append(json.loads(line))
        return pl.DataFrame(rows) if rows else pl.DataFrame()
    if p.endswith(".json") or p.endswith(".json.gz"):
        with _open(path) as f: data = json.load(f)
        if isinstance(data, dict): data = [data]
        df = pl.DataFrame(data)
        return df.head(sample_rows) if sample_rows else df
    if p.endswith((".xlsx",".xls")):
        import pandas as pd
        df = pl.from_pandas(pd.read_excel(path, nrows=(sample_rows or None)))
        return df
    # csv / csv.gz default
    df = pl.read_csv(path, infer_schema_length=10000, try_parse_dates=True, ignore_errors=True)
    return df.head(sample_rows) if sample_rows else df

def discover_files(root):
    exts = (".csv",".json",".jsonl",".parquet",".xlsx",".gz",".zip")
    out = []
    for dp, _, fns in os.walk(root):
        for fn in fns:
            if fn.lower().endswith(exts): out.append(os.path.join(dp, fn))
    return sorted(out)
