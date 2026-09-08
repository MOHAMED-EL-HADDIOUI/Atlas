"""LIVE (§23-24): real Dex OIDC via auth-code flow (requests), then JWKS/signature/
issuer/audience/expiry validation, role mapping, RBAC matrix incl. negative cases."""
import sys, os, re, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests

ISS = os.getenv("OIDC_ISSUER", "http://localhost:5556/dex")
HOST = "http://localhost:5556"  # Dex serves under /dex path prefix; ISS already contains it
CLIENT_ID = "atlas-web"
CLIENT_SECRET = "atlas-secret"
REDIRECT = "http://localhost:3000/callback"

s = requests.Session()
disc = s.get(ISS + "/.well-known/openid-configuration", timeout=15).json()
auth_ep, token_ep, jwks_uri = disc["authorization_endpoint"], disc["token_endpoint"], disc["jwks_uri"]

# 1) start auth-code flow (no redirects followed manually)
r = s.get(auth_ep, params={"client_id": CLIENT_ID, "redirect_uri": REDIRECT,
    "response_type": "code", "scope": "openid email groups profile", "state": "atlas123"},
    allow_redirects=False, timeout=15)
assert r.status_code == 302, r.status_code
loc = r.headers["Location"]
assert "/dex/auth/local" in loc, loc

# 2) login page -> find POST target (same URL pattern with ?req=)
r2 = s.get(loc if loc.startswith("http") else HOST + loc, timeout=15)
m = re.search(r'action="([^"]+)"', r2.text)
assert m, "login form not found"
post_url = m.group(1).replace("&amp;", "&")
if post_url.startswith("/"):
    post_url = HOST + post_url
req_id = re.search(r"[?&]req=([^&\"']+)", r2.text + loc)
post_url = post_url + ("&req=" + req_id.group(1) if req_id and "req=" not in post_url else "")

# 3) submit static-password credentials (Dex local connector: login + password)
r3 = s.post(post_url, data={"login": "admin@atlas.local", "password": "atlas-demo-pass"},
            allow_redirects=False, timeout=15)
assert r3.status_code in (303, 302), (r3.status_code, r3.text[:200])
fin = r3.headers["Location"]
if fin.startswith("/"):
    fin = HOST + fin
# 4) approval step (skipApprovalScreen=true usually skips straight to callback)
cb = fin
if "code=" not in cb:
    r4 = s.get(fin, allow_redirects=False, timeout=15)
    if r4.status_code in (303, 302) and "code=" not in r4.headers.get("Location", ""):
        nxt = r4.headers["Location"]
        r4 = s.get(nxt if nxt.startswith("http") else HOST + nxt, allow_redirects=False, timeout=15)
        # approval form auto-submit
        m2 = re.search(r'action="([^"]+)"', r4.text or "")
        if m2:
            au = m2.group(1)
            r4 = s.post(au if au.startswith("http") else HOST + au,
                        data={"approval": "approve"},
                        allow_redirects=False, timeout=15)
    cb = r4.headers.get("Location", "")
assert "code=" in cb, f"no auth code: {cb[:200]}"
code = re.search(r"[?&]code=([^&]+)", cb).group(1)

# 5) code exchange
tok = s.post(token_ep, data={"grant_type": "authorization_code", "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET, "redirect_uri": REDIRECT, "code": code}, timeout=15).json()
assert "id_token" in tok, f"code exchange failed: {tok}"
id_token = tok["id_token"]

# 6) JWKS signature + issuer + audience + expiry validation
import jwt
key = jwt.PyJWKClient(jwks_uri).get_signing_key_from_jwt(id_token).key
claims = jwt.decode(id_token, key, algorithms=["RS256"], audience=CLIENT_ID,
                    issuer=ISS, options={"require": ["exp", "iss", "aud"]})
print("claims email=", claims.get("email"), "groups=", claims.get("groups"))
assert claims["email"] == "admin@atlas.local" and time.time() < claims["exp"]

# 7) negatives: wrong audience / tampered signature must fail
try:
    jwt.decode(id_token, key, algorithms=["RS256"], audience="wrong", issuer=ISS)
    raise AssertionError("wrong audience accepted!")
except jwt.InvalidAudienceError:
    print("negative audience check OK")
try:
    jwt.decode(id_token[:-4] + "AAAA", key, algorithms=["RS256"], audience=CLIENT_ID, issuer=ISS)
    raise AssertionError("tampered token accepted!")
except jwt.InvalidTokenError:
    print("negative signature check OK")

# 8) RBAC matrix against real role mapping
from packages.auth.rbac import can
assert can("ADMIN", "pipelines.run") and not can("VIEWER", "pipelines.run")
assert can("OPERATOR", "pipelines.run") and not can("OPERATOR", "connections.write")
print("OIDC_LIVE_OK")
