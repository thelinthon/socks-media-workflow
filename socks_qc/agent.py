"""Bounded local tool registry; no arbitrary execution."""
from .qc import check
from .reach import cross_reach, compare
from .performance import performance
from .storage import save_result

TOOLS={"qc":check,"reach":cross_reach,"reach_compare":compare,"performance":performance}
REQUIRED={"qc":["rows"],"reach":["channels"],"reach_compare":["plan","actual"],"performance":["rows","budget","start","end","cutoff"]}
def dispatch(task,args,db=None):
    if task not in TOOLS or not isinstance(args,dict):
        raise ValueError("unsupported task")
    missing=[k for k in REQUIRED[task] if k not in args]
    if missing:
        return {"status":"needs_input","questions":["Please confirm "+k for k in missing]}
    if task in ("reach","reach_compare"):
        groups=[args["channels"]] if task=="reach" else [args["plan"],args["actual"]]
        missing=set()
        for group in groups:
            for row in group:
                for k in ("audience","geography","pool","pool_source","pool_date","period","reach_source","reach","channel"):
                    if row.get(k) is None or row.get(k)=="":
                        missing.add(k)
                if row.get("planner_confirmed") is not True:
                    missing.add("planner_confirmed")
        if missing:
            return {"status":"needs_input","questions":["Planner: confirm "+k for k in sorted(missing)]}
    try:
        result=TOOLS[task](**args)
    except (ValueError,KeyError,TypeError,ArithmeticError):
        return {"status":"blocked","reason":"Invalid or incompatible input; verify source and scope."}
    status="blocked" if isinstance(result,list) and any(r.get("status")=="blocked" for r in result) else "needs_review"
    payload={"status":status,"task":task,"result":result}
    if db is not None:
        payload["job_id"]=save_result(db,[payload])["job_id"]
    return payload
