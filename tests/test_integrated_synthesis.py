import runpy
import unittest
from pathlib import Path


class IntegratedSynthesisTest(unittest.TestCase):
    def test_retained_crosswalk(self):
        directory = Path(__file__).resolve().parents[1] / "research" / "integrated-synthesis-v1"
        mod = runpy.run_path(str(directory / "replay.py"))
        rows = mod["build"]()
        self.assertEqual(rows, mod["load"]("integrated-synthesis-v1/crosswalk.json"))
        self.assertEqual([r["number"] for r in rows], list(range(276, 283)))
        self.assertEqual(sum(r["western_hard_6deg"] for r in rows), 1)
        self.assertEqual(sum(r["vedic_saturn_to_mercury"] for r in rows), 1)
        self.assertEqual(sum(r["voluntary_net_change_scaled_pp"] > 0 for r in rows), 2)
