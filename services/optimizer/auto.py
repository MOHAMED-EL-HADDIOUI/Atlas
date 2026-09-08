"""Auto-apply only low-risk optimizations per policy (compact, refresh metadata, retry)."""
from packages.auth.policy import AUTO_ALLOWED
def auto_apply(suggestion):
    if suggestion in AUTO_ALLOWED: return {"applied": True, "suggestion": suggestion}
    return {"applied": False, "requires_approval": True, "suggestion": suggestion}
