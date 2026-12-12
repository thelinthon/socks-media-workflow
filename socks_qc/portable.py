"""Host-neutral JSON tool boundary; no file paths, network or persistence."""
import json
from .product import run
TASKS=("qc","reach","reach_compare","performance","claims","scenario","incremental","curve","optimize")
def invoke(task,args):
    if task not in TASKS or not isinstance(args,dict):
        return {"status":"blocked","reason":"Unsupported task or arguments"}
    try:
        if len(json.dumps(args,allow_nan=False))>1_000_000:
            raise ValueError("oversized")
        return json.loads(json.dumps(run(task,args),default=str,allow_nan=False))
    except Exception:
        return {"status":"blocked","reason":"Invalid input; verify scope and schema"}
