"""Drift (PSI/KS/JS) + anomaly (EWMA/zscore/IQR/volume/freshness). Stats first, ML optional."""
from __future__ import annotations
import math
from collections import Counter
def psi(expected, actual, bins=10):
    lo=min(expected+actual); hi=max(expected+actual)
    if hi==lo: return 0.0
    w=(hi-lo)/bins; tot=0.0
    for i in range(bins):
        a=lo+i*w; b=a+w
        e=sum(1 for v in expected if a<=v<b or (i==bins-1 and v==hi))/max(len(expected),1)+1e-6
        ac=sum(1 for v in actual if a<=v<b or (i==bins-1 and v==hi))/max(len(actual),1)+1e-6
        tot+=(ac-e)*math.log(ac/e)
    return round(tot,4)
def ks_stat(a,b):
    sa=sorted(a); sb=sorted(b)
    pts=sorted(set(sa+sb)); fa=fb=0; m=0.0
    for p in pts:
        fa=sum(1 for v in sa if v<=p)/max(len(sa),1); fb=sum(1 for v in sb if v<=p)/max(len(sb),1)
        m=max(m,abs(fa-fb))
    return round(m,4)
def js_divergence(p_counts, q_counts):
    keys=set(p_counts)|set(q_counts); tot=0.0
    ps=sum(p_counts.values()); qs=sum(q_counts.values())
    for k in keys:
        p=p_counts.get(k,0)/ps+1e-9; q=q_counts.get(k,0)/qs+1e-9; m=(p+q)/2
        tot+=0.5*(p*math.log(p/m)+q*math.log(q/m))
    return round(tot,4)
def drift_report(old_profile, new_profile):
    out=[]
    oc={c["name"]:c for c in old_profile.get("columns",[])}; nc={c["name"]:c for c in new_profile.get("columns",[])}
    for k in oc.keys()&nc.keys():
        a,b=oc[k],nc[k]
        if abs(a.get("null_ratio",0)-b.get("null_ratio",0))>0.05:
            out.append({"column":k,"kind":"null-rate anomaly","before":a["null_ratio"],"after":b["null_ratio"]})
    return out
def volume_anomaly(history, current, z=3.0):
    if len(history)<5: return {"anomaly":False,"reason":"insufficient history"}
    mu=sum(history)/len(history); var=sum((x-mu)**2 for x in history)/len(history); sd=var**0.5 or 1
    score=abs(current-mu)/sd
    return {"anomaly":score>z,"z":round(score,2),"mean":mu}
def ewma_anomaly(series, alpha=0.3, z=3.0):
    if not series: return []
    e=series[0]; out=[]
    for i,v in enumerate(series[1:],1):
        e=alpha*v+(1-alpha)*e
        if abs(v-e)>z*(abs(e)*0.2+1): out.append({"index":i,"value":v,"ewma":round(e,3)})
    return out
