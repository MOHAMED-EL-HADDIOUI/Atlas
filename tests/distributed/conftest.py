import os, pytest
LIVE = os.getenv("ATLAS_LIVE", "1") == "1"
requires_live = pytest.mark.skipif(not LIVE, reason="needs live stack (ATLAS_LIVE=1)")
def cfg():
    from packages.common.config import load
    return load("live")
