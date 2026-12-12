import unittest
from decimal import Decimal
from socks_qc.reach import cross_reach,channel_metrics,compare
class ReachTests(unittest.TestCase):
    def rows(self,values):
        return [dict(channel=str(i),pool=100,reach=v,audience="DEMO",geography="TW",period="Jan",pool_source="synthetic",pool_date="2026-01-01",planner_confirmed=True,reach_source="synthetic") for i,v in enumerate(values)]
    def test_golden(self):
        self.assertEqual(cross_reach(self.rows([40,60,50]))["fraction"],Decimal(".88"))
    def test_edges(self):
        self.assertEqual(cross_reach(self.rows([0,0]))["fraction"],0)
        self.assertEqual(cross_reach(self.rows([0,100]))["fraction"],1)
    def test_pool(self):
        r=self.rows([40,60]); r[1]["pool"]=200
        with self.assertRaises(ValueError): cross_reach(r)
    def test_duplicate(self):
        r=self.rows([40,60]); r[1]["channel"]=r[0]["channel"]
        with self.assertRaises(ValueError): cross_reach(r)
    def test_confirmation(self):
        r=self.rows([40]); r[0]["planner_confirmed"]=False
        with self.assertRaises(ValueError): cross_reach(r)
    def test_compare(self):
        self.assertEqual(compare(self.rows([40,60,50]),self.rows([45,65,45]))["gap_pp"],Decimal("1.412500"))
    def test_metrics(self):
        self.assertEqual(channel_metrics(100,1000,50,100)["cpm"],100)
        with self.assertRaises(ValueError): channel_metrics(100,1000,101,100)
