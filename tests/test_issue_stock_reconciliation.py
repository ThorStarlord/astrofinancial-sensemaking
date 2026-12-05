import runpy
import unittest
from decimal import Decimal as D
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1] / "research/issue-stock-reconciliation-v1/study.py"


class IssueStockReconciliationTest(unittest.TestCase):
    def test_reported_pu_decomposition(self):
        m = runpy.run_path(str(STUDY))
        a = (D("101"), D("10"), D("10"))
        b = (D("134"), D("12"), D("11"))
        self.assertEqual(m["decompose"](a, b), (D("21"), D("11"), D("1")))

    def test_boundaries_and_coupon_not_quantity_retirement(self):
        m = runpy.run_path(str(STUDY))
        a, b = "2026-06", "2026-07"
        ordinary = ("tesouro prefixado", "2028-01-01")
        payout = ("tesouro educa+", "2030-01-01")
        exit_issue = ("tesouro ipca+", "2026-07-01")
        entry = ("tesouro selic", "2029-01-01")
        stock = {
            (a, *ordinary): (D(100), D(10), D(10)),
            (b, *ordinary): (D(132), D(12), D(11)),
            (a, *payout): (D(50), D(5), D(10)),
            (b, *payout): (D(55), D(5), D(11)),
            (a, *exit_issue): (D(20), D(2), D(10)),
            (b, *entry): (D(30), D(3), D(10)),
        }
        cash = {k: {} for k in m["KINDS"]}
        cash["sales"][(b, *ordinary)] = [D(30), D(3), 1, 1]
        cash["early"][(b, *ordinary)] = [D(10), D(1), 1, 1]
        cash["coupon"][(b, *ordinary)] = [D(5), D(10), 1, 1]
        cash["maturity"][(b, *payout)] = [D(2), D(5), 1, 1]
        row = m["compare"](stock, cash, a, b)
        self.assertEqual(row["key_counts"], {"continuing": 2, "opening_only": 1, "closing_only": 1})
        self.assertEqual(row["quantity_diagnostic"]["le_0.1"], 1)
        self.assertEqual(row["quantity_diagnostic"]["payout_maturity_unresolved"], 1)
        self.assertEqual(row["totals_brl"]["stock_change"], D(47))
        self.assertEqual(row["totals_brl"]["boundary_change"], D(10))
        self.assertEqual(row["totals_brl"]["net_cash"], D(13))
        self.assertEqual(row["largest_quantity_residual_examples"][0]["quantity_residual"], D(0))
