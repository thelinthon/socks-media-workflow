"""Explicit, read-only workbook mapping; no fuzzy joins."""
from pathlib import Path
from datetime import date, datetime, timedelta
from collections import defaultdict
from zipfile import ZipFile
import math
from .qc import check, number

def read_table(path, spec):
    path = Path(path)
    if path.suffix.lower() not in (".xlsx", ".xlsb"):
        raise ValueError("unsupported workbook")
    if path.stat().st_size > 20_000_000:
        raise ValueError("workbook too large")
    with ZipFile(path) as z:
        if sum(x.file_size for x in z.infolist()) > 100_000_000:
            raise ValueError("expanded workbook too large")
    sheet, header, columns = spec["sheet"], spec["header_row"], spec["columns"]
    if type(header) is not int or not 1 <= header <= 1000 or len(set(columns.values())) != len(columns):
        raise ValueError("invalid mapping")
    def extract(rows, binary=False):
        result = []
        positions = None
        for i, cells in enumerate(rows, 1):
            if i > 100001:
                raise ValueError("row limit")
            if i == header:
                positions = {}
                for field, name in columns.items():
                    matches = [j for j,v in enumerate(cells) if v == name]
                    if len(matches) != 1:
                        raise ValueError("missing or ambiguous header: "+field)
                    positions[field] = matches[0]
            elif i > header and positions is not None:
                row = {k:cells[j] if j < len(cells) else None for k,j in positions.items()}
                if all(v is None or v == "" for v in row.values()):
                    continue
                for k in ("start","end","actual_date","cutoff"):
                    v = row.get(k)
                    if isinstance(v, datetime):
                        row[k] = v.date().isoformat()
                    elif isinstance(v, date):
                        row[k] = v.isoformat()
                    elif binary and isinstance(v,(int,float)) and not isinstance(v,bool):
                        if spec.get("date_system") != "1900" or not math.isfinite(v) or v < 61 or v != int(v):
                            raise ValueError("XLSB date requires explicit 1900 system and whole serial")
                        row[k] = (date(1899,12,30)+timedelta(days=int(v))).isoformat()
                row["_source"] = f"{path.name}:{sheet}!row {i}"
                result.append(row)
        if positions is None or not result:
            raise ValueError("empty mapped table")
        return result
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=False, keep_links=False)
        try:
            ws = book[sheet]
            if (ws.max_column or 0) > 500:
                raise ValueError("column limit")
            def values():
                for cells in ws.iter_rows(max_col=ws.max_column or 500):
                    yield [None if c.data_type == "f" or c.data_type == "e" else c.value for c in cells]
            return extract(values())
        finally:
            book.close()
    from pyxlsb import open_workbook
    if spec.get("values_only_confirmed") is not True:
        raise ValueError("XLSB requires confirmed values-only export; formula provenance unavailable")
    with open_workbook(str(path)) as book:
        with book.get_sheet(sheet) as ws:
            def values():
                for cells in ws.rows(sparse=False):
                    if any(c.c >= 500 for c in cells):
                        raise ValueError("column limit")
                    row = [None]*(max((c.c for c in cells),default=-1)+1)
                    for c in cells:
                        row[c.c] = c.v
                    yield row
            return extract(values(), True)

KEY = ("campaign","platform","market","objective","buying_type","flight")
PLAN = KEY + ("start","end","currency","budget","plan_version","kpi","kpi_target")
ACTUAL = KEY + ("delivery_id","start","end","actual_date","cutoff","currency","budget","spend","impressions","clicks","views","kpi")
def reconcile(plans, actuals):
    def key(r):
        return tuple(r.get(k) for k in KEY)
    def valid(r, fields):
        return all(r.get(k) is not None and r.get(k) != "" for k in fields)
    def valid_key(r):
        return all(isinstance(r.get(k),str) and r[k].strip() for k in KEY)
    index = defaultdict(list)
    for p in plans:
        if valid_key(p):
            index[key(p)].append(p)
    normalized, extra = [], []
    seen = set()
    for a in actuals:
        matches = index.get(key(a),[]) if valid_key(a) else []
        f = []
        if not valid(a, ACTUAL) or not valid_key(a):
            f.append("ACTUAL_FIELDS_MISSING")
        if len(matches) != 1:
            f.append("PLAN_NOT_FOUND" if not matches else "AMBIGUOUS_PLAN")
        p = matches[0] if len(matches)==1 else {}
        if p:
            seen.add(key(p))
            if not valid(p, PLAN):
                f.append("PLAN_FIELDS_MISSING")
            for k in ("start","end","kpi"):
                if a.get(k) != p.get(k):
                    f.append("PLAN_MISMATCH:"+k)
            try:
                number(p.get("kpi_target"))
            except (ValueError,ArithmeticError,TypeError):
                f.append("INVALID_KPI_TARGET")
        r = {**a,"plan_campaign":p.get("campaign"),"plan_currency":p.get("currency"),"plan_budget":p.get("budget"),"plan_version":p.get("plan_version"),"plan_source":p.get("_source"),"actual_source":a.get("_source")}
        normalized.append(r)
        extra.append(f)
    result = check(normalized)
    for r,f in zip(result,extra):
        r["findings"].extend(f)
        if r["findings"]:
            r["status"]="blocked"
    for p in plans:
        if not valid_key(p) or key(p) not in seen:
            result.append({"campaign":p.get("campaign"),"plan_source":p.get("_source"),"status":"blocked","findings":["PLAN_WITHOUT_UNIQUE_ACTUAL_MATCH"]})
    return result
