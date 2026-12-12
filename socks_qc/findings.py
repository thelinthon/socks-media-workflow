"""PPTX text extraction and explicit claim checks; no causal inference."""
from pathlib import Path
from zipfile import ZipFile
from .qc import number

def extract(path):
    from pptx import Presentation
    path=Path(path)
    if path.suffix.lower()!=".pptx" or path.stat().st_size>20_000_000:
        raise ValueError("unsupported or oversized PPTX")
    with ZipFile(path) as z:
        if sum(x.file_size for x in z.infolist())>100_000_000:
            raise ValueError("expanded PPTX too large")
    result=[]
    for i,slide in enumerate(Presentation(path).slides,1):
        for j,shape in enumerate(slide.shapes,1):
            if shape.has_text_frame:
                result.append({"slide":i,"shape":j,"text":shape.text})
            if shape.has_table:
                for r,row in enumerate(shape.table.rows,1):
                    for c,cell in enumerate(row.cells,1):
                        result.append({"slide":i,"shape":j,"row":r,"column":c,"text":cell.text})
    return result

def verify_claims(claims,evidence):
    result=[]
    for claim in claims:
        key=claim.get("evidence_id")
        source=evidence.get(key)
        findings=[]
        if not source or not source.get("source") or source.get("status")!="verified":
            findings.append("UNVERIFIED_EVIDENCE")
        else:
            for field in ("metric","period","campaign","unit"):
                if not claim.get(field) or claim.get(field)!=source.get(field):
                    findings.append("MISMATCH:"+field)
            try:
                if abs(number(claim["value"])-number(source["value"]))>number(claim.get("tolerance",0)):
                    findings.append("VALUE_MISMATCH")
            except (KeyError,ValueError,ArithmeticError,TypeError):
                findings.append("INVALID_VALUE")
        if claim.get("causal"):
            findings.append("CAUSALITY_REQUIRES_REVIEW")
        result.append({"slide":claim.get("slide"),"evidence_id":key,"findings":findings,"status":"blocked" if findings else "needs_review"})
    return result
