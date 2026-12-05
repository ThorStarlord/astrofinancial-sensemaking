import json
import runpy
import unittest
from pathlib import Path


class StockExposureTest(unittest.TestCase):
    def test_published_crosswalk(self):
        root = Path(__file__).resolve().parents[1]
        rows = runpy.run_path(str(root / "research/stock-exposure-v1/replay.py"))["build"]()
        self.assertEqual(len(rows), 5)
        self.assertEqual(sum("groups" in r for r in rows), 4)
        self.assertTrue(all(abs(v) <= .00501 for r in rows
                            for v in r["publication_difference_bn"].values()))
        self.assertAlmostEqual(rows[2]["net_recorded_bn"], -2.212732, places=6)
        self.assertAlmostEqual(rows[2]["delta_stock_bn"], -.3, places=6)
        self.assertEqual(rows[2]["delta_active"], 23962)
        self.assertAlmostEqual(rows[-1]["cash_stock_residual_bn"], 3.033042, places=6)
        for r in rows[1:]:
            self.assertEqual(max(r["groups"], key=lambda g:
                                 r["groups"][g]["early_cash_over_prior_stock_pct"]), "selic")

    def test_actual_stock_source_receipt(self):
        root = Path(__file__).resolve().parents[1] / "research/stock-exposure-v1"
        receipt = json.loads((root / "stock-source-receipt.json").read_text(encoding="utf-8"))
        published = {r["period"]: r for r in json.loads((root / "published-aggregates.json").read_text(encoding="utf-8"))["sources"]}
        result = receipt["result"]
        self.assertEqual(result["max_month"], "2026-09")
        self.assertEqual(result["selected_rows"], 240)
        self.assertEqual(result["duplicate_extra_rows"], 0)
        self.assertEqual(result["flags"], {})
        self.assertEqual(receipt["source"]["license"], "odc-odbl")
        groups = {"selic": ("tesouro selic", "tesouro reserva"),
                  "fixed": ("tesouro prefixado", "tesouro prefixado com juros semestrais"),
                  "inflation": ("tesouro educa+", "tesouro renda+", "tesouro ipca+",
                                "tesouro ipca+ com juros semestrais", "tesouro igpm+ com juros semestrais")}
        count = 0
        for month, total in result["stock_bn"].items():
            self.assertLessEqual(abs(total - published[month]["stock_bn"]), .05000001)
            count += 1
            for group, labels in groups.items():
                actual = sum(result["type_stock_bn"][month][label] for label in labels)
                self.assertLessEqual(abs(actual - published[month]["groups_bn"][group]), .05000001)
                count += 1
        self.assertEqual(count, 16)
        self.assertEqual(len(receipt["publication_rounding_checks"]), count)
