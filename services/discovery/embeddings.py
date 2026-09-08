"""Vector search (pgvector in PG when available; in-memory cosine fallback)."""
from __future__ import annotations
import math
_store = {}
def _emb(text):
    v = [0.0] * 32
    for i, ch in enumerate(text[:256]): v[i % 32] += ord(ch)
    n = math.sqrt(sum(x * x for x in v)) or 1
    return [x / n for x in v]
def index(kind, id, text): _store[(kind, id)] = (_emb(text), text)
def search(text, kind=None, k=5):
    q = _emb(text)
    scored = []
    for (kk, i), (v, t) in _store.items():
        if kind and kk != kind: continue
        s = sum(a * b for a, b in zip(q, v)); scored.append((s, kk, i, t))
    return sorted(scored, reverse=True)[:k]
