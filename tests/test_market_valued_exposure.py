import json
import runpy
import unittest
from decimal import Decimal as D
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1] / "research/market-valued-exposure-v1/study.py"


class MarketValuedExposureTest(unittest.TestCase):
    def test_alias_and_excluded_par_product(self):
        m = runpy.run_path(str(STUDY))
        date = "2026-06"
        r = ("tesouro renda+", "2049-12-15")
        reserve = ("tesouro reserva", "2036-01-01")
        stock = {(date,*r):(D(100),D(10),D(10)), (date,*reserve):(D(50),D(5),D(10))}
        quotes = {(date,"tesouro renda+ aposentadoria extra",r[1]):D(12),
                  (date,*reserve):D(99)}
        exact = m["mark"](stock,quotes,date)
        alias = m["mark"](stock,quotes,date,alias=True)
        self.assertIsNone(exact[r]["mark"])
        self.assertEqual(alias[r]["mark"],D(120))
        self.assertIsNone(alias[reserve]["mark"])
        self.assertEqual(alias[reserve]["status"],"separate_par_product")
        summary=m["summarize"](list(alias.values()))
        self.assertEqual(summary["covered_accrual"],D(100))
        self.assertEqual(summary["gap"],D(20))
        self.assertEqual(summary["missing_accrual"],D(50))
        self.assertEqual(m["endpoint"]("2026-06"),"2026-06-30")

    def test_common_mark_and_same_numerator(self):
        m = runpy.run_path(str(STUDY))
        a,b="2026-06","2026-07"
        k=("tesouro prefixado","2028-01-01")
        missing=("tesouro reserva","2036-01-01")
        stock={(a,*k):(D(100),D(10),D(10)),(b,*k):(D(132),D(12),D(11)),
               (a,*missing):(D(50),D(5),D(10)),(b,*missing):(D(60),D(6),D(10))}
        quotes={(a,*k):D(12),(b,*k):D(13)}
        flows={s:{} for s in m["old"]["KINDS"]}
        flows["sales"]={(b,*k):[D(24)],(b,*missing):[D(10)]}
        t=m["transition"](m["mark"](stock,quotes,a),m["mark"](stock,quotes,b),flows,b)
        self.assertEqual(t["common_marked_n"],1)
        self.assertEqual(t["common"]["market_change"],D(36))
        self.assertEqual(t["common"]["market_quantity_effect"],D(25))
        self.assertEqual(t["common"]["market_price_effect"],D(11))
        self.assertEqual(t["common"]["accrual_change"],D(32))
        self.assertEqual(t["common"]["gap_change"],D(4))
        self.assertEqual(t["cash_intensity"]["sales"]["uncovered_cash"],D(10))
        self.assertEqual(t["cash_intensity"]["sales"]["cash_over_accrual_pct"],D(24))
        self.assertEqual(t["cash_intensity"]["sales"]["cash_over_mark_pct"],D(20))

    def test_retained_research_and_event_results(self):
        result=json.loads((STUDY.parent/"result.json").read_text(encoding="utf-8"))
        follow=json.loads((STUDY.parent/"integrated-event-result.json").read_text(encoding="utf-8"))
        self.assertEqual(len(result["sources"]),6)
        self.assertTrue(all(v["matches_prior"] for v in result["sources"].values()))
        self.assertEqual(len(result["checks"]),16)
        self.assertTrue(all(c["within_cent"] for c in result["checks"]))
        self.assertEqual(sum(e["alias"]["covered_n"] for e in result["endpoints"].values()),236)
        for e in result["endpoints"].values():
            z=e["alias"]
            self.assertEqual(D(z["covered_mark"])-D(z["covered_accrual"]),D(z["gap"]))
            self.assertEqual(z["missing"]["separate_par_product"]["n"],1)
            self.assertEqual(z["n"]-z["covered_n"],1)
        for t in result["transitions"]:
            c={k:D(v) for k,v in t["common"].items()}
            self.assertEqual(c["market_change"],c["market_quantity_effect"]+c["market_price_effect"])
            self.assertEqual(c["gap_change"],c["market_change"]-c["accrual_change"])
            for i in t["cash_intensity"].values():
                self.assertEqual(D(i["all_cash"]),D(i["covered_cash"])+D(i["uncovered_cash"]))
        self.assertTrue(follow["same_source_digests_as_initial_run"])
        self.assertTrue(follow["same_endpoint_and_transition_results"])
        self.assertEqual([e["number"] for e in follow["events"]],[280,281])
        self.assertEqual([e["opening_month"] for e in follow["events"]],["2026-06","2026-08"])
        for event in follow["events"]:
            self.assertLess(event["opening_month"],event["before_dates"][0][:7])
            for issue in event["issues"].values():
                p=[D(x) for x in issue["base_pu"]]
                q=D(issue["opening_reference_qty"])
                self.assertEqual(D(issue["constant_qty_price_change_after"]),q*(p[2]-p[1]))
        self.assertLess(D(follow["events"][0]["issues"]["long"]["constant_qty_price_change_after"]),D(0))
        self.assertGreater(D(follow["events"][1]["issues"]["long"]["constant_qty_price_change_after"]),D(0))
