from decimal import Decimal
from .qc import number

def cross_reach(channels):
    """Model estimate, never measured cross-platform deduplication."""
    if not channels:
        raise ValueError("missing channels")
    seen=set(); remaining=Decimal(1); base=None
    for row in channels:
        name=row["channel"]
        if not isinstance(name,str) or not name.strip() or name.strip().casefold() in seen:
            raise ValueError("invalid or duplicate channel")
        seen.add(name.strip().casefold())
        pool=number(row["pool"])
        scope=tuple(row[k] for k in ("audience","geography","period","pool_source","pool_date"))
        if not pool or any(not isinstance(x,str) or not x.strip() for x in scope) or row.get("planner_confirmed") is not True:
            raise ValueError("planner confirmation required")
        if base is None: base=(pool,scope)
        if base!=(pool,scope): raise ValueError("incompatible population or scope")
        if not row.get("reach_source"): raise ValueError("missing reach source")
        reach=number(row["reach"])
        if reach>pool: raise ValueError("reach exceeds pool")
        remaining*=1-reach/pool
    fraction=1-remaining
    return {"fraction":fraction,"people":base[0]*fraction,"pool":base[0],"method":"random_duplication_estimate","scope":base[1]}

def channel_metrics(spend, impressions, reach, pool):
    s,i,r,p=map(number,(spend,impressions,reach,pool))
    if not p or r>p or r>i: raise ValueError("invalid reach or pool")
    return {"penetration":r/p,"cpm":s*1000/i if i else None,"frequency":i/r if r else None,"cpr":s/r if r else None}

def compare(plan,actual):
    p,a=cross_reach(plan),cross_reach(actual)
    if p["pool"]!=a["pool"] or p["scope"]!=a["scope"]:
        raise ValueError("incompatible plan and actual scope")
    return {"plan":p,"actual":a,"gap_pp":(a["fraction"]-p["fraction"])*100,"incremental_people":a["people"]-p["people"]}
