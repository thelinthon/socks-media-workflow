import unittest,io
from pptx import Presentation
from socks_qc.product import run
from socks_qc.profile import update
from socks_qc.provider import suggest
class ProductTests(unittest.TestCase):
    def test_ppt_upload(self):
        p=Presentation();s=p.slides.add_slide(p.slide_layouts[0]);s.shapes.title.text="Synthetic";b=io.BytesIO();p.save(b)
        r=run("ppt",{},{"deck":("demo.pptx",b.getvalue())})
        self.assertEqual(r["status"],"needs_review")
        self.assertTrue(any(x["text"]=="Synthetic" for x in r["result"]))
    def test_invalid(self):
        self.assertEqual(run("ppt",{},{"deck":("demo.exe",b"x")})["status"],"blocked")
    def test_profile(self):
        p=update({},{"audience":"DEMO"})["profile"]
        self.assertEqual(update(p,{"pool":100})["profile"]["audience"],"DEMO")
    def test_consent(self):
        self.assertEqual(suggest("reach")["status"],"needs_confirmation")

    def test_optimizer(self):
        c=dict(channel="A",pool=1000,audience="DEMO",geography="TW",period="Jan",pool_source="synthetic",pool_date="2026-01-01",planner_confirmed=True,budget=10,cpm=100,frequency=2)
        r=run("optimize",{"candidates":[[c],[{**c,"cpm":50}]]})
        self.assertEqual(r["result"]["best_index"],1)
    def test_formula_upload(self):
        from openpyxl import Workbook
        w=Workbook();w.active["A1"]="=B1";b=io.BytesIO();w.save(b)
        r=run("formula",{},{"workbook":("demo.xlsx",b.getvalue())})
        self.assertEqual(r["status"],"blocked")
        self.assertIn("CACHE_MISSING",r["result"][0]["findings"])
