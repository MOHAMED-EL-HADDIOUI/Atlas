"""Schema discovery: types, nullability, PK/FK candidates, drift diff with severity + impact."""
from __future__ import annotations
import polars as pl
def infer_schema(df: pl.DataFrame, profile=None) -> dict:
    cols=[]
    for c in df.columns:
        s=df[c]; nulls=s.null_count()
        pk_candidate=False
        try: pk_candidate = s.n_unique()==len(s) and nulls==0 and len(s)>0
        except Exception: pass
        cols.append({"name":c,"type":str(s.dtype),"nullable":nulls>0,"pk_candidate":pk_candidate})
    fks=[]
    for c in df.columns:
        if c.endswith("_id") and c!="id":
            fks.append({"column":c,"references_hint":c[:-3]})
    return {"columns":cols,"foreign_keys":fks,"version":1}
SEV = {"TYPE_CHANGED":"HIGH","COLUMN_REMOVED":"HIGH","NULLABILITY_CHANGED":"MEDIUM",
       "COLUMN_ADDED":"LOW","COLUMN_RENAMED":"MEDIUM","ENUM_CHANGED":"MEDIUM"}
def diff_schemas(old: dict, new: dict) -> dict:
    o={c["name"]:c for c in old.get("columns",[])}; n={c["name"]:c for c in new.get("columns",[])}
    changes=[]
    for k in o.keys()-n.keys(): changes.append({"type":"COLUMN_REMOVED","column":k,"severity":"HIGH"})
    for k in n.keys()-o.keys(): changes.append({"type":"COLUMN_ADDED","column":k,"severity":"LOW"})
    for k in o.keys()&n.keys():
        if o[k]["type"]!=n[k]["type"]: changes.append({"type":"TYPE_CHANGED","column":k,"from":o[k]["type"],"to":n[k]["type"],"severity":"HIGH"})
        elif o[k]["nullable"]!=n[k]["nullable"]: changes.append({"type":"NULLABILITY_CHANGED","column":k,"severity":"MEDIUM"})
    return {"changes":changes,"breaking":any(c["severity"]=="HIGH" for c in changes),
            "summary":f"{len(changes)} change(s), breaking={any(c['severity']=='HIGH' for c in changes)}"}
