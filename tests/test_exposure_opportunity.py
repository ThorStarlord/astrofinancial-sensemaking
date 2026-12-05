import runpy
import unittest
from decimal import Decimal as D
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1] / "research/exposure-opportunity-v1/study.py"


class ExposureOpportunityTest(unittest.TestCase):
    def test_quote_is_not_execution(self):
        m = runpy.run_path(str(STUDY))
        self.assertEqual(m["classify"]([20,20,20], None),
                         "positive_buy_quote/no_reported_purchase")
        self.assertEqual(m["classify"](None, [D(10),D(1),1,1]),
                         "no_exact_quote/reported_purchase")
        self.assertEqual(m["classify"]([20,0,20], None),
                         "quote_without_positive_buy_pu/no_reported_purchase")

    def test_opening_exposure_and_absent_category(self):
        m = runpy.run_path(str(STUDY))
        a,b = "2026-06","2026-07"
        old = ("tesouro prefixado", "2028-01-01")
        new = ("tesouro prefixado", "2030-01-01")
        stock = {(a,*old):(D(100),D(10),D(10)),
                 (b,*old):(D(80),D(8),D(10)),
                 (b,*new):(D(40),D(4),D(10))}
        cash = {"sales":{(b,*new):[D(40),D(4),1,1]},
                "early":{(b,*old):[D(20),D(2),1,1]}, "maturity":{}}
        quote = {(b,*old):[20,20,20]}
        row = m["compare"](stock,cash,quote,a,b)
        self.assertEqual(row["totals"]["opening_stock_keys"],1)
        self.assertEqual(row["totals"]["purchase_cash_brl"],D(40))
        self.assertEqual(row["totals"]["purchase_cash_opening_keys_brl"],D(0))
        self.assertEqual(row["totals"]["early_cash_over_opening_stock_pct"],D(20))
        self.assertEqual(row["purchases_without_exact_quote"][0]["maturity"],new[1])
        self.assertEqual(row["quoted_no_purchase_largest_opening"][0]["purchase_present"],False)
        self.assertIsNone(row["purchases_without_exact_quote"][0]["purchase_qty_intensity_pct"])
        self.assertIsNone(m["intensity"]([D(10),D(1),0,1],D(10)))
