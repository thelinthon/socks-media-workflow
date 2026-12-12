import json, unittest
from pathlib import Path
from socks_qc.qc import check

class QC(unittest.TestCase):
    def setUp(self):
        self.row = json.loads((Path(__file__).resolve().parents[1]/"examples/synthetic.json").read_text())[0]
    def test_golden(self):
        self.assertEqual(check([self.row])[0]["findings"], [])
    def test_metric(self):
        self.row["cpc"] = 10
        self.assertIn("METRIC_MISMATCH:cpc",check([self.row])[0]["findings"])
    def test_duplicates(self):
        self.assertTrue(all("DUPLICATE_DELIVERY" in x["findings"] for x in check([self.row,self.row])))
    def test_dates(self):
        self.row["actual_date"]="2025-12-31"
        self.assertIn("PERIOD_MISMATCH",check([self.row])[0]["findings"])
    def test_budget(self):
        self.row["budget"]=2000
        self.assertIn("BUDGET_MISMATCH",check([self.row])[0]["findings"])
    def test_partial(self):
        result=check([None,self.row])
        self.assertEqual([r["status"] for r in result],["blocked","needs_review"])
    def test_zero(self):
        self.row["clicks"]=0
        self.assertIn("ZERO_DENOMINATOR:cpc",check([self.row])[0]["findings"])
    def test_missing(self):
        del self.row["plan_source"]
        self.assertIn("MISSING:plan_source",check([self.row])[0]["findings"])
