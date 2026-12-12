import unittest
from socks_qc.portable import invoke
class PortableTests(unittest.TestCase):
    def test_reject_path_task(self):
        self.assertEqual(invoke("workbook",{})["status"],"blocked")
    def test_invalid(self):
        self.assertEqual(invoke("reach",{"channels":[None]})["status"],"blocked")
    def test_missing(self):
        self.assertEqual(invoke("reach",{})["status"],"needs_input")
    def test_golden(self):
        rows=[dict(channel=n,reach=r,pool=100,audience="DEMO",geography="TW",period="Jan",pool_source="synthetic",pool_date="2026-01-01",planner_confirmed=True,reach_source="synthetic") for n,r in zip("ABC",[40,60,50])]
        result=invoke("reach",{"channels":rows})
        self.assertAlmostEqual(float(result["result"]["people"]),88)
