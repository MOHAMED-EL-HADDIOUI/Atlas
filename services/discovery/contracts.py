"""Data contracts: schema+quality+freshness; violations -> DATA_CONTRACT_VIOLATION."""
def check_contract(contract: dict, profile: dict, freshness_min=9999):
    errs=[]
    cols={c["name"]:c for c in profile.get("columns",[])}
    for name, spec in contract.get("schema",{}).items():
        if name not in cols: errs.append(f"missing column {name}")
        elif not spec.get("nullable",True) and cols[name]["null_count"]>0:
            errs.append(f"nulls in non-nullable {name}")
    if freshness_min > contract.get("freshness",{}).get("max_delay_minutes",10**9):
        errs.append("freshness SLA breached")
    return {"ok":not errs,"violations":errs,
            "code":None if not errs else "DATA_CONTRACT_VIOLATION"}
