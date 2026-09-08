"""Prometheus-style counters (in-memory; export via /metrics in Go gateway)."""
from collections import Counter
_c = Counter()
def inc(name, labels=""):
    _c[(name,labels)] += 1
def snapshot(): return {f"{k[0]}{{{k[1]}}}": v for k,v in _c.items()}
