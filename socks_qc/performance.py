from datetime import date
from decimal import Decimal
from .qc import number

def ratio(n,d):
    return n/d if d else None

def performance(rows, budget, start, end, cutoff, target=None, kpi=None, threshold=None):
    start,end,cutoff=map(date.fromisoformat,(start,end,cutoff))
    if end<start or not rows:
        raise ValueError("invalid period or empty actuals")
    ids=[r["delivery_id"] for r in rows]
    if any(not isinstance(x,str) or not x.strip() for x in ids) or len(set(ids))!=len(ids):
        raise ValueError("duplicate or missing delivery ID")
    for r in rows:
        if not start<=date.fromisoformat(r["actual_date"])<=min(end,cutoff):
            raise ValueError("actual outside reporting period")
    for field in ("currency","campaign","platform","objective","buying_type"):
        if any(not isinstance(r.get(field),str) or not r[field].strip() for r in rows) or len({r[field] for r in rows})!=1:
            raise ValueError("incompatible "+field)
    b=number(budget)
    totals={k:sum((number(r[k]) for r in rows),Decimal(0)) for k in ("spend","impressions","clicks","views")}
    s,i,c,v=(totals[k] for k in ("spend","impressions","clicks","views"))
    metrics={"cpm":ratio(s*1000,i),"cpc":ratio(s,c),"cpv":ratio(s,v),"ctr":ratio(c,i),"vtr":ratio(v,i)}
    elapsed=max(0,(min(end,cutoff)-start).days+1)
    fraction=Decimal(elapsed)/Decimal((end-start).days+1)
    spend_fraction=ratio(s,b)
    gap=None if spend_fraction is None else spend_fraction-fraction
    result={"totals":totals,"metrics":metrics,"elapsed_fraction":fraction,"spend_fraction":spend_fraction,"pacing_gap":gap,"forecast":ratio(s,fraction),"remaining_budget":b-s,"threshold_status":"Not defined" if threshold is None else "Outside threshold" if gap is not None and abs(gap)>number(threshold) else "Within threshold" if gap is not None else "Unavailable","forecast_basis":"linear inclusive calendar days; assumes no pauses or bursts"}
    if target is not None:
        t=number(target)
        actual=metrics.get(kpi,totals.get(kpi))
        if actual is None or not t:
            result["achievement"]=None
        else:
            result["achievement"]=ratio(t,actual) if kpi in ("cpm","cpc","cpv") else ratio(actual,t)
    return result

def yoy(current, previous):
    c,p=number(current),number(previous)
    return ratio(c-p,p)
