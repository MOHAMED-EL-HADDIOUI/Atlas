"""PII detection: rules+stats, labels possible/probable/confirmed — never claim certainty w/o evidence."""
from __future__ import annotations
import re
RULES={"email":r"^[^@\s]+@[^@\s]+\.[^@\s]+$","phone":r"^\+?[\d\s\-()]{7,}$"}
def scan_column(name, values):
    lname=name.lower(); hits={}
    for k,rx in RULES.items():
        m=sum(1 for v in values[:2000] if isinstance(v,str) and re.search(rx,v))/max(min(len(values),2000),1)
        hits[k]=round(m,3)
    pii_keys=("email","phone","ssn","address","name","ip","card")
    name_hint = any(k in lname for k in pii_keys)
    score=max(hits.values()) if hits else 0
    if score>0.9 or (name_hint and score>0.5): level="confirmed"
    elif score>0.5 or name_hint: level="probable"
    elif score>0.1: level="possible"
    else: level=None
    return {"column":name,"level":level,"signals":hits,"name_hint":name_hint}
def mask_email(v):
    if not isinstance(v,str) or "@" not in v: return "***"
    u,d=v.split("@",1); return (u[0]+"***@"+d) if u else "***@"+d
