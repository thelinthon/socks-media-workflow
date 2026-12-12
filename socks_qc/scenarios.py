from decimal import Decimal
from .qc import number
from .reach import cross_reach

def scenario(channels):
    rows=[]; spend=Decimal(0)
    for c in channels:
        budget,cpm,freq=map(number,(c["budget"],c["cpm"],c["frequency"]))
        if not cpm or freq<1: raise ValueError("invalid cost or frequency")
        rows.append({**c,"reach":budget*1000/cpm/freq,"reach_source":"modeled CPM and frequency"})
        spend+=budget
    result=cross_reach(rows)
    return {**result,"spend":spend,"cpr":spend/result["people"] if result["people"] else None}

def incremental(base,expanded):
    a,b=scenario(base),scenario(expanded)
    if a["scope"]!=b["scope"] or a["pool"]!=b["pool"]: raise ValueError("scope mismatch")
    delta=b["people"]-a["people"]; cost=b["spend"]-a["spend"]
    return {"incremental_people":delta,"incremental_cost":cost,"incremental_cpr":cost/delta if delta>0 and cost>=0 else None}

def curve_pacing(actual, daily_budget, cutoff):
    from datetime import date
    cutoff=date.fromisoformat(cutoff)
    if not daily_budget: raise ValueError("missing approved curve")
    planned=sum((number(v) for k,v in daily_budget.items() if date.fromisoformat(k)<=cutoff),Decimal(0))
    total=sum((number(v) for v in daily_budget.values()),Decimal(0))
    spend=number(actual)
    return {"planned_to_date":planned,"total_budget":total,"actual":spend,"gap":spend-planned,"achievement":spend/planned if planned else None}
