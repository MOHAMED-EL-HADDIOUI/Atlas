"""JWT auth (PyJWT) + RBAC enforcement helper."""
from __future__ import annotations
import os, datetime
def issue(sub, role="VIEWER", tenant="default", exp_min=60):
    import jwt
    now = datetime.datetime.now(datetime.timezone.utc)
    return jwt.encode({"sub": sub, "role": role, "tenant": tenant,
        "exp": now + datetime.timedelta(minutes=exp_min)}, os.getenv("JWT_SECRET", "change-me"), algorithm="HS256")
def verify(token):
    import jwt
    return jwt.decode(token, os.getenv("JWT_SECRET", "change-me"), algorithms=["HS256"])
