"""Configurable retention: raw 90d, quality 1y, audit 2y, logs 30d. Never hard-coded."""
DEFAULTS = {"raw_days": 90, "quality_days": 365, "audit_days": 730, "logs_days": 30}
def expired(kind, age_days, policy=None):
    p = {**DEFAULTS, **(policy or {})}
    key = {"raw": "raw_days", "quality": "quality_days", "audit": "audit_days", "logs": "logs_days"}[kind]
    return age_days > p[key]
