import tempfile, unittest
from pathlib import Path
from openpyxl import Workbook
from socks_qc.workbook import read_table, reconcile
class WorkbookTests(unittest.TestCase):
    def test_xlsx(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"demo.xlsx"
            w=Workbook(); s=w.active
            s.append(["Campaign","Spend"]); s.append(["DEMO",100]); s.append(["B","=1+2"]); w.save(p)
            r=read_table(p,{"sheet":"Sheet","header_row":1,"columns":{"campaign":"Campaign","spend":"Spend"}})
            self.assertEqual(r[0]["spend"],100)
            self.assertIsNone(r[1]["spend"])
    def test_duplicate_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"demo.xlsx"
            w=Workbook(); w.active.append(["X","X"]); w.active.append([1,2]); w.save(p)
            with self.assertRaises(ValueError):
                read_table(p,{"sheet":"Sheet","header_row":1,"columns":{"campaign":"X"}})
    def setUp(self):
        self.p=dict(campaign="DEMO",platform="Meta",market="TW",objective="traffic",buying_type="CPC",flight="1",start="2026-01-01",end="2026-01-31",currency="TWD",budget=1000,plan_version="v1",kpi="CPC",kpi_target=1,_source="plan:row2")
        self.a={**self.p,"delivery_id":"1","actual_date":"2026-01-02","cutoff":"2026-01-03","spend":100,"impressions":10000,"clicks":100,"views":500,"cpc":1,"_source":"actual:row2"}
    def test_join(self):
        self.assertEqual(reconcile([self.p],[self.a])[0]["findings"],[])
    def test_ambiguous(self):
        self.assertIn("AMBIGUOUS_PLAN",reconcile([self.p,self.p],[self.a])[0]["findings"])
    def test_wrong_kpi(self):
        self.a["kpi"]="CPM"
        self.assertIn("PLAN_MISMATCH:kpi",reconcile([self.p],[self.a])[0]["findings"])
    def test_unmatched(self):
        self.a["flight"]="2"
        r=reconcile([self.p],[self.a])
        self.assertIn("PLAN_NOT_FOUND",r[0]["findings"])
        self.assertEqual(len(r),2)
