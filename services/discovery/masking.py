"""Data masking: hash / mask / tokenize / redact / synthetic replacement."""
from __future__ import annotations
import hashlib
def hash_v(v, salt="atlas"): return hashlib.sha256(f"{salt}:{v}".encode()).hexdigest()[:16]
def mask(v, keep=1):
    s = str(v)
    if "@" in s: u, d = s.split("@", 1); return u[:keep] + "***@" + d
    return s[:keep] + "***" if len(s) > keep else "***"
def tokenize(v, vault=None):
    t = "tok_" + hash_v(v)[:12]
    if vault is not None: vault[t] = v
    return t
def redact(v): return "***REDACTED***"
def apply(series, fn_name="mask"):
    fn = {"hash": hash_v, "mask": mask, "redact": redact}.get(fn_name, mask)
    return [fn(v) for v in series]
