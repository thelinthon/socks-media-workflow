from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation

def number(value):
    if isinstance(value, bool):
        raise ValueError("boolean")
    n = Decimal(str(value))
    if not n.is_finite() or n < 0:
        raise ValueError("invalid number")
    return n

def check(rows):
    keys = Counter(r.get("delivery_id") for r in rows if isinstance(r, dict) and isinstance(r.get("delivery_id"), str))
    output = []
    for i, r in enumerate(rows):
        f = []
        if not isinstance(r, dict):
            output.append({"row":i+1,"status":"blocked","findings":["INVALID_RECORD"]})
            continue
        required = ("campaign","plan_campaign","delivery_id","plan_source","actual_source","plan_version","currency","plan_currency","start","end","actual_date","cutoff","budget","plan_budget","spend","impressions","clicks","views")
        for k in required:
            if r.get(k) is None or r.get(k) == "":
                f.append("MISSING:"+k)
        for k in ("campaign","plan_campaign","delivery_id","plan_source","actual_source","plan_version","currency","plan_currency"):
            if not isinstance(r.get(k), str) or not r[k].strip():
                f.append("INVALID:"+k)
        if r.get("campaign") != r.get("plan_campaign"):
            f.append("CAMPAIGN_MISMATCH")
        if r.get("currency") != r.get("plan_currency"):
            f.append("CURRENCY_MISMATCH")
        if isinstance(r.get("delivery_id"), str) and keys[r["delivery_id"]] > 1:
            f.append("DUPLICATE_DELIVERY")
        try:
            start,end,actual,cutoff = [date.fromisoformat(r[k]) for k in ("start","end","actual_date","cutoff")]
            if not start <= actual <= min(end,cutoff):
                f.append("PERIOD_MISMATCH")
        except (KeyError,TypeError,ValueError):
            f.append("INVALID_DATE")
        try:
            budget,plan,spend,imp,clicks,views = [number(r[k]) for k in ("budget","plan_budget","spend","impressions","clicks","views")]
            if budget != plan:
                f.append("BUDGET_MISMATCH")
            for metric,n,d,scale in (("cpm",spend,imp,1000),("cpc",spend,clicks,1),("cpv",spend,views,1),("ctr",clicks,imp,1),("vtr",views,imp,1)):
                if metric not in r:
                    continue
                if d == 0:
                    f.append("ZERO_DENOMINATOR:"+metric)
                    continue
                expected = n/d*scale
                tolerance = Decimal("0.00005") if metric in ("ctr","vtr") else Decimal("0.005")
                if abs(number(r[metric])-expected) > tolerance:
                    f.append("METRIC_MISMATCH:"+metric)
        except (KeyError,TypeError,ValueError,InvalidOperation,ArithmeticError):
            f.append("INVALID_NUMERIC_INPUT")
        output.append({"row":i+1,"campaign":r.get("campaign"),"plan_source":r.get("plan_source"),"actual_source":r.get("actual_source"),"status":"blocked" if f else "needs_review","findings":f})
    return output
