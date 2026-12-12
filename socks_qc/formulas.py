"""Conservative XLSX static formula inspection; not an Excel evaluator."""
from openpyxl import load_workbook
from openpyxl.formula import Tokenizer
from openpyxl.utils.cell import range_boundaries
from pathlib import Path
from zipfile import ZipFile

def inspect(path, expected_sheets=None):
    path=Path(path)
    if path.suffix.lower()!=".xlsx" or path.stat().st_size>20_000_000:
        raise ValueError("unsupported or oversized XLSX")
    with ZipFile(path) as z:
        if sum(x.file_size for x in z.infolist())>100_000_000:
            raise ValueError("expanded workbook too large")
    book=load_workbook(path,read_only=True,data_only=False,keep_links=False)
    cached=load_workbook(path,read_only=True,data_only=True,keep_links=False)
    out=[]
    try:
        for ws in book:
            if (ws.max_row or 0)>100000 or (ws.max_column or 0)>500:
                raise ValueError("sheet limit")
            for row,cache in zip(ws.iter_rows(),cached[ws.title].iter_rows()):
                for cell,cc in zip(row,cache):
                    if cell.data_type!="f":
                        continue
                    loc=ws.title+"!"+cell.coordinate
                    f=[]; refs=[]
                    if cc.value is None: f.append("CACHE_MISSING")
                    if cc.data_type=="e": f.append("CACHE_ERROR")
                    if not isinstance(cell.value,str):
                        out.append({"cell":loc,"references":[],"findings":["UNSUPPORTED_FORMULA"],"status":"blocked"})
                        continue
                    try:
                        for token in Tokenizer(cell.value).items:
                            if token.subtype=="ERROR": f.append("FORMULA_ERROR")
                            if token.type=="FUNC" and token.subtype=="OPEN" and token.value.upper().rstrip("(") in ("INDIRECT","OFFSET"):
                                f.append("DYNAMIC_REFERENCE")
                            if token.type=="OPERAND" and token.subtype=="RANGE":
                                ref=token.value
                                refs.append(ref)
                                if "[" in ref: f.append("EXTERNAL_OR_STRUCTURED_REFERENCE"); continue
                                sheet,addr=ref.rsplit("!",1) if "!" in ref else (ws.title,ref)
                                sheet=sheet.strip("'").replace("''","'")
                                if sheet not in book.sheetnames: f.append("UNKNOWN_SHEET")
                                try:
                                    bounds=range_boundaries(addr)
                                    if any(x is None for x in bounds): f.append("UNBOUNDED_RANGE")
                                except ValueError: f.append("UNRESOLVED_REFERENCE")
                                if expected_sheets and loc in expected_sheets and sheet not in expected_sheets[loc]: f.append("UNEXPECTED_SHEET")
                    except Exception:
                        f.append("UNPARSEABLE_FORMULA")
                    if len(refs)!=len(set(refs)): f.append("REPEATED_REFERENCE_REVIEW")
                    f.append("CACHE_FRESHNESS_UNVERIFIED")
                    out.append({"cell":loc,"references":refs,"findings":sorted(set(f)),"status":"blocked"})
        return out
    finally:
        book.close(); cached.close()
