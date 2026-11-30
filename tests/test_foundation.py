import csv
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/astrofinancial-sensemaking/scripts'))
from astrofinancial.astronomy import lunar_features, crossed
from astrofinancial.cli import demo_inputs
from astrofinancial.study import read_rows, run, timestamp, validate_manifest


class GeometryTests(unittest.TestCase):
    def test_tithi_boundaries(self):
        self.assertEqual(lunar_features(0,0)['tithi'],1)
        self.assertEqual(lunar_features(0,11.999)['tithi'],1)
        self.assertEqual(lunar_features(0,12)['tithi'],2)
        self.assertEqual(lunar_features(0,180)['paksha'],'krishna')
        self.assertEqual(lunar_features(0,359.999)['tithi'],30)
        self.assertEqual(lunar_features(350,2)['tithi'],2)

    def test_shared_rotation(self):
        self.assertEqual(lunar_features(10,100),lunar_features(350,80))

    def test_crossings(self):
        self.assertTrue(crossed(350,12,0))
        self.assertTrue(crossed(175,180,180))
        self.assertFalse(crossed(180,190,180))
        self.assertFalse(crossed(350,355,0))
        with self.assertRaises(ValueError):crossed(90,80,0)

    def test_invalid_coordinates(self):
        for bad in [-1,360,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):lunar_features(0,bad)


class ContractTests(unittest.TestCase):
    def test_utc_and_naive(self):
        self.assertEqual(timestamp('2024-01-01T16:00:00-05:00'),timestamp('2024-01-01T21:00:00Z'))
        with self.assertRaises(ValueError):timestamp('2024-01-01')

    def test_manifest(self):
        with self.assertRaises(ValueError):validate_manifest({})

    def test_duplicate_and_nonfinite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.csv'
            p.write_text('timestamp,close\n2024-01-01T00:00:00Z,1\n2024-01-01T00:00:00+00:00,2\n')
            with self.assertRaises(ValueError):read_rows(p,['close'])
            p.write_text('timestamp,close\n2024-01-01T00:00:00Z,nan\n')
            with self.assertRaises(ValueError):read_rows(p,['close'])

    def test_mismatched_timestamps(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,m=demo_inputs(d)
            lines=e.read_text().splitlines();e.write_text('\n'.join(lines[:-1])+'\n')
            with self.assertRaisesRegex(ValueError,'match exactly'):run(p,e,m)

    def test_synthetic_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,m=demo_inputs(d);a=run(p,e,m);b=run(p,e,m)
            self.assertEqual(a,b)
            self.assertEqual(a['evidence_status'],'software-probe-only')
            self.assertEqual(a['sample']['raw_sessions'],2606)
            self.assertEqual(a['sample']['holdout'],776)
            self.assertLess(a['sample']['train_end'],a['sample']['holdout_start'])
            self.assertEqual(a['sample']['purged'],1)
            for v in a['models'].values():
                self.assertEqual(set(v['holdout_mse']),{'mean','F','W','V','WV','FW','FV','FWV','C','P'})
                self.assertTrue(all(math.isfinite(x) for x in v['holdout_mse'].values()))
                self.assertAlmostEqual(v['F_minus_FWV_mse'],v['holdout_mse']['F']-v['holdout_mse']['FWV'])

if __name__ == '__main__':
    unittest.main()
