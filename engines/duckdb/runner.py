"""DuckDB runner facade used by CLI + worker."""
from services.execution.local import run_medallion
def run(*a,**k): return run_medallion(*a,**k)
