"""Reference auth middleware for the Go gateway (Python mirror for tests)."""
from packages.auth.rbac import can
def authorize(role, action):
    if not can(role, action): raise PermissionError(f"{role} cannot {action}")
    return True
