import json
import unittest
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]/"research/reflexive-material-feedback-v1"


class ReflexiveFeedbackWitnessTest(unittest.TestCase):
    def test_reference_witness(self):
        w=json.loads((CASE/"geometry-witness.json").read_text(encoding="utf-8"))
        rows={r[0]:r for r in w["rows"]}
        self.assertEqual(list(rows),["2022-09-22","2022-09-23","2022-09-28","2022-10-10","2022-10-11","2022-10-14","2023-01-12"])
        self.assertEqual(len(w["body_order"]),10)
        self.assertEqual(len(w["vedic_body_order"]),7)
        for r in rows.values():
            self.assertEqual(len(r[1]),10)
            self.assertEqual(len(r[2]),10)
            self.assertEqual(len(r[3]),7)
            self.assertTrue(all(0<=x<360 for x in r[1]+r[3]))
        def orb(r,a,b,target):
            x,y=(r[1][w["body_order"].index(k)] for k in (a,b))
            return abs(abs((x-y+180)%360-180)-target)
        for r in list(rows.values())[:-1]:
            self.assertLess(orb(r,"saturn","uranus",90),1)
        self.assertGreater(orb(rows["2023-01-12"],"saturn","uranus",90),6)
        self.assertAlmostEqual(orb(rows["2022-09-23"],"sun","mercury",0),.442830,places=5)
        self.assertAlmostEqual(orb(rows["2022-09-28"],"mars","saturn",120),.104807,places=5)
        self.assertAlmostEqual(orb(rows["2022-10-11"],"mars","neptune",90),.195093,places=5)
        self.assertAlmostEqual(orb(rows["2022-10-14"],"venus","saturn",120),.298111,places=5)
        def directed(r,a,b):
            x,y=(int(r[3][w["vedic_body_order"].index(k)]//30) for k in (a,b))
            return (y-x)%12+1
        for r in list(rows.values())[:-1]:
            self.assertEqual(directed(r,"saturn","jupiter"),3)
            self.assertEqual(directed(r,"jupiter","mercury"),7)
        self.assertEqual(directed(rows["2022-09-28"],"saturn","moon"),10)
        self.assertEqual(directed(rows["2022-09-28"],"saturn","mercury"),9)
        self.assertEqual(w["slow_square_daily_samples"]["n"],23)
        self.assertLess(w["slow_square_daily_samples"]["max_orb"],1)
        self.assertLess(w["jan12_mars_speed_samples"]["18"],0)
        self.assertGreater(w["jan12_mars_speed_samples"]["24"],0)
        self.assertEqual(rows["2022-09-23"][4]["mercury"],["Libra","Virgo"])
        self.assertEqual(rows["2022-09-28"][7]["nakshatra"],["Chitra","Swati"])
