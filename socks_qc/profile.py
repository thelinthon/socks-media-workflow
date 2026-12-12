FIELDS=("audience","geography","pool","pool_source","pool_date","period")
def update(profile,answers,confirm=False):
    result={k:profile[k] for k in FIELDS if k in profile}
    result.update({k:answers[k] for k in FIELDS if k in answers})
    missing=[k for k in FIELDS if result.get(k) is None or result.get(k)==""]
    from .qc import number
    if not missing and not number(result["pool"]): missing.append("pool")
    result["planner_confirmed"]=not missing and confirm is True
    return {"profile":result,"questions":["Planner: confirm "+k for k in missing],"status":"needs_review" if result["planner_confirmed"] else "needs_input"}
