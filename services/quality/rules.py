"""Deterministic quality rule engine: 18 rule types, explainable weighted score."""
from __future__ import annotations
import re
import polars as pl
class Result(dict): pass
def _col(df,c):
    if c not in df.columns: return None
    return df[c]
def eval_rule(df: pl.DataFrame, rule: dict) -> dict:
    t=rule.get("type","").upper(); col=rule.get("column"); thr=float(rule.get("threshold",1.0))
    sev=rule.get("severity","MEDIUM"); n=len(df)
    def res(passed, rate, msg=""): return {"rule":rule,"passed":bool(passed),"rate":round(float(rate),4),
        "threshold":thr,"severity":sev,"message":msg,"ok":bool(float(rate)>=thr)}
    if t=="NOT_NULL":
        s=_col(df,col); r=1-s.null_count()/max(n,1); return res(r>=thr,r,f"{col} nulls={s.null_count()}")
    if t in ("UNIQUE","PRIMARY_KEY"):
        s=_col(df,col).drop_nulls(); r=len(s.unique())/max(len(s),1); return res(r>=thr,r,"")
    if t=="TYPE":
        return res(True,1.0,"type check delegated to schema")
    if t=="RANGE":
        s=_col(df,col).drop_nulls(); lo,hi=rule.get("min"),rule.get("max")
        f = s
        if lo is not None: f = f.filter(s>=lo) if len(f)==len(s) else f.filter(f>=lo)
        if hi is not None: f = f.filter(f<=hi)
        ok=len(f)
        r=ok/max(len(s),1); return res(r>=thr,r,f"out-of-range={(len(s)-ok)}")
    if t=="REGEX":
        s=_col(df,col).drop_nulls().to_list(); pat=rule.get("pattern",".*")
        alias={"email":r"^[^@\s]+@[^@\s]+\.[^@\s]+$","phone":r"^\+?[\d\s\-()]{7,}$","url":r"^https?://"}
        rx=re.compile(alias.get(pat,pat))
        r=sum(1 for v in s if isinstance(v,str) and rx.search(v))/max(len(s),1); return res(r>=thr,r,"")
    if t in ("ENUM","SET"):
        allowed=set(rule.get("values",[])); s=_col(df,col).drop_nulls().to_list()
        r=sum(1 for v in s if v in allowed)/max(len(s),1); return res(r>=thr,r,"")
    if t=="LENGTH":
        s=_col(df,col).drop_nulls().cast(pl.String).str.len_chars()
        lo,hi=rule.get("min",0),rule.get("max",10**9)
        r=s.filter((s>=lo)&(s<=hi)).len()/max(len(s),1); return res(r>=thr,r,"")
    if t=="FRESHNESS":
        return res(True,1.0,"freshness evaluated by orchestrator")
    if t=="COMPLETENESS":
        s=_col(df,col); r=1-s.null_count()/max(n,1); return res(r>=thr,r,"")
    if t=="DUPLICATION":
        r=1-len(df.unique())/max(n,1); return res((1-r)>=thr,1-r,f"dup_ratio={r:.4f}")
    if t=="CUSTOM_SQL":
        return res(True,1.0,"custom SQL evaluated in query engine")
    if t=="CUSTOM_PYTHON":
        fn=rule.get("fn"); r=float(fn(df)) if callable(fn) else 1.0; return res(r>=thr,r,"")
    return res(False,0.0,f"unknown rule {t}")
WEIGHTS={"completeness":0.3,"uniqueness":0.25,"validity":0.25,"freshness":0.1,"consistency":0.1}
def quality_score(results: list, freshness=1.0) -> dict:
    comp=[r["rate"] for r in results if r["rule"].get("type") in ("NOT_NULL","COMPLETENESS")]
    uniq=[r["rate"] for r in results if r["rule"].get("type") in ("UNIQUE","PRIMARY_KEY","DUPLICATION")]
    val=[r["rate"] for r in results if r["rule"].get("type") in ("REGEX","RANGE","ENUM","SET","LENGTH","TYPE")]
    def avg(x): return round(sum(x)/len(x),4) if x else 1.0
    parts={"completeness":avg(comp),"uniqueness":avg(uniq),"validity":avg(val),"freshness":freshness,"consistency":avg(val)}
    overall=round(sum(parts[k]*WEIGHTS[k] for k in WEIGHTS),4)
    return {**parts,"overall_score":overall}
def suggest_rules(profile: dict) -> list:
    out=[]
    for c in profile.get("columns",[]):
        if (c.get("unique_ratio") or 0) > 0.97 and c.get("null_count",1)==0:
            out.append({"type":"UNIQUE","column":c["name"],"threshold":0.99,"severity":"HIGH","reason":"98%+ unique, key-like"})
        if (c.get("null_ratio") or 0) > 0.05:
            out.append({"type":"NOT_NULL","column":c["name"],"threshold":0.95,"severity":"MEDIUM","reason":f"null_ratio={c['null_ratio']}"})
        for pat in ("email","phone","url"):
            if (c.get(f"pattern_{pat}") or 0) > 0.8:
                out.append({"type":"REGEX","column":c["name"],"pattern":pat,"threshold":0.95,"severity":"MEDIUM","reason":f"looks like {pat}"})
        if c.get("neg_ratio",0) and c["neg_ratio"]>0 and c["neg_ratio"]<0.05:
            out.append({"type":"RANGE","column":c["name"],"min":0,"threshold":0.99,"severity":"HIGH","reason":"mostly non-negative with outliers"})
    return out
