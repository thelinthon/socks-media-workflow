"""Local product boundary: explicit upload slots, no user-controlled paths."""
import json,tempfile
from pathlib import Path
from .agent import dispatch
from .workbook import read_table,reconcile
from .formulas import inspect
from .findings import extract,verify_claims
from .scenarios import scenario,incremental,curve_pacing
from .storage import save_result
from .optimizer import optimize

EXTRA={"workbook":("plan","actual"),"formula":("workbook",),"ppt":("deck",),"claims":(),"scenario":(),"incremental":(),"curve":(),"optimize":()}
def run(task,args,uploads=None,db=None):
    if task not in EXTRA:
        return dispatch(task,args,db)
    uploads=uploads or {}
    if set(uploads)!=set(EXTRA[task]):
        return {"status":"needs_input","questions":["Provide upload slots: "+", ".join(EXTRA[task])]}
    try:
        with tempfile.TemporaryDirectory() as d:
            paths={}
            for slot,(name,data) in uploads.items():
                ext=Path(name).suffix.lower()
                allowed=(".pptx",) if slot=="deck" else (".xlsx",) if task=="formula" else (".xlsx",".xlsb")
                if ext not in allowed or not isinstance(data,bytes) or len(data)>20_000_000:
                    raise ValueError("invalid upload")
                p=Path(d)/(slot+ext);p.write_bytes(data);paths[slot]=p
            if task=="workbook":
                result=reconcile(read_table(paths["plan"],args["plan"]),read_table(paths["actual"],args["actual"]))
            elif task=="formula": result=inspect(paths["workbook"],args.get("expected_sheets"))
            elif task=="ppt": result=extract(paths["deck"])
            else: result={"claims":verify_claims,"scenario":scenario,"incremental":incremental,"curve":curve_pacing,"optimize":optimize}[task](**args)
        status="blocked" if isinstance(result,list) and any(x.get("status")=="blocked" for x in result) else "needs_review"
        payload={"status":status,"task":task,"result":result}
        if db is not None: payload["job_id"]=save_result(db,[payload])["job_id"]
        return payload
    except Exception:
        return {"status":"blocked","reason":"Invalid upload or arguments; verify mapping and format."}
