"""Finite candidate comparison; not continuous or globally optimal."""
from .scenarios import scenario
def optimize(candidates):
    if not candidates or len(candidates)>1000: raise ValueError("invalid candidate count")
    results=[scenario(c) for c in candidates]
    base=results[0]
    if any(r["scope"]!=base["scope"] or r["pool"]!=base["pool"] or r["spend"]!=base["spend"] for r in results):
        raise ValueError("incompatible candidate scope or budget")
    best=max(range(len(results)),key=lambda i:results[i]["people"])
    return {"best_index":best,"results":results,"method":"finite candidate ranking; fixed CPM/frequency"}
