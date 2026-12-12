import unittest,tempfile
from pathlib import Path
from socks_qc.agent import dispatch
from socks_qc.routing import route
from socks_qc.scenarios import curve_pacing
class AgentTests(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(dispatch("reach",{})["status"],"needs_input")
    def test_planner(self):
        self.assertEqual(dispatch("reach",{"channels":[{}]})["status"],"needs_input")
    def test_route(self):
        self.assertEqual(route("reach",lambda t,c:'{"task":"reach"}')["status"],"needs_confirmation")
        with self.assertRaises(ValueError): route("x",lambda t,c:'{"task":"shell"}')
    def test_curve(self):
        self.assertEqual(curve_pacing(40,{"2026-01-01":30,"2026-01-02":70},"2026-01-01")["gap"],10)
    def test_runtime(self):
        with tempfile.TemporaryDirectory() as d:
            r=dispatch("qc",{"rows":[None]},Path(d)/"jobs.sqlite")
            self.assertEqual(r["status"],"blocked")
            self.assertTrue(r["job_id"])
