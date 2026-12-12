import unittest,tempfile,sqlite3
from pathlib import Path
from decimal import Decimal
from openpyxl import Workbook
from pptx import Presentation
from socks_qc.performance import performance,yoy
from socks_qc.formulas import inspect
from socks_qc.findings import extract,verify_claims
from socks_qc.storage import save_result
class Intelligence(unittest.TestCase):
    def test_weighted(self):
        r=dict(delivery_id="1",actual_date="2026-01-01",currency="TWD",campaign="DEMO",platform="Meta",objective="traffic",buying_type="CPC",spend=100,impressions=1000,clicks=100,views=200)
        s={**r,"delivery_id":"2","spend":200,"clicks":50}
        x=performance([r,s],600,"2026-01-01","2026-01-02","2026-01-01")
        self.assertEqual(x["metrics"]["cpc"],Decimal(2))
        self.assertEqual(x["pacing_gap"],0)
        with self.assertRaises(ValueError): performance([r,r],600,"2026-01-01","2026-01-02","2026-01-01")
    def test_yoy(self):
        self.assertEqual(yoy(120,100),Decimal(".2"))
        self.assertIsNone(yoy(1,0))
    def test_formula(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.xlsx"; w=Workbook(); w.active["A1"]="=SUM(B1,B1)"; w.save(p)
            r=inspect(p)[0]
            self.assertIn("REPEATED_REFERENCE_REVIEW",r["findings"])
            self.assertIn("CACHE_MISSING",r["findings"])
    def test_ppt(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.pptx"; w=Presentation(); s=w.slides.add_slide(w.slide_layouts[0]); s.shapes.title.text="DEMO CPC 2"; w.save(p)
            self.assertTrue(any("DEMO CPC" in x["text"] for x in extract(p)))
        e=dict(metric="CPC",period="Jan",campaign="DEMO",unit="TWD",value=2,source="synthetic",status="verified")
        c={**e,"value":3,"evidence_id":"a","slide":1}
        self.assertIn("VALUE_MISMATCH",verify_claims([c],{"a":e})[0]["findings"])
    def test_storage(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"jobs.sqlite"; x=save_result(p,[{"status":"blocked"}])
            with sqlite3.connect(p) as db:
                self.assertEqual(db.execute("SELECT status FROM jobs WHERE id=?",(x["job_id"],)).fetchone()[0],"blocked")
