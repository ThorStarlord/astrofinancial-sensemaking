import csv
import hashlib
import importlib.util
import json
import math
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/astrofinancial-sensemaking/scripts'))
from astrofinancial.astronomy import western_aspects,sidereal_classification
from astrofinancial.approximate import compare_reference
from astrofinancial.cli import demo_inputs,main
from astrofinancial.controls import align_controls
from astrofinancial.events import describe_events
from astrofinancial.market import normalize_sessions
from astrofinancial.snapshot import snapshot
from astrofinancial.study import run,timestamp,FRAME,read_rows,sha


class UpstreamTests(unittest.TestCase):
    def test_pinned_math_and_notices(self):
        base=ROOT/'skills/astrofinancial-sensemaking/scripts/astrofinancial/_vendor'
        for name,expected in [('hermetic_math.py','c3c02d0d8d59f6d6542c51c4ce9c20f8a5ea74c9'),('HERMETIC_LICENSE.txt','e3e88a2c19d728053d20eea9fe82c9cd4a26528f'),('ARYAMINUS_LICENSE.txt','8e22c45329b0184c2ca1b3edc2c906f0d47ef986')]:
            b=(base/name).read_bytes(); self.assertEqual(hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest(),expected)

    def test_event_arithmetic(self):
        # Known exact simple-return fixture, separate from upstream implementation.
        a=describe_events([100,110,99,99,121],[0,1,2,4],(1,2))
        self.assertEqual(a['1']['events'],3)
        self.assertEqual(a['1']['tail_excluded'],1)
        self.assertAlmostEqual(a['1']['average_return'],0.0)
        self.assertAlmostEqual(a['1']['baseline_bullish_probability'],0.5)
        self.assertAlmostEqual(a['1']['conditional_bullish_probability'],1/3)
        self.assertEqual(a['2']['selected_session_indexes'],[0,2])
        self.assertEqual(a['2']['overlap_excluded'],1)
        self.assertAlmostEqual(a['2']['average_return'],((-0.01)+(121/99-1))/2)
        self.assertEqual(a['2']['baseline_count'],3)
        self.assertIsNone(describe_events([1,2,3],[],(1,))['1']['average_return'])
        with self.assertRaises(ValueError):describe_events([1,2,3],[1,1],(1,))
        with self.assertRaises(ValueError):describe_events([1,0,3],[1],(1,))

    def test_aspects_and_sidereal(self):
        self.assertEqual(western_aspects(359,1,3)[0]['aspect'],'conjunction')
        self.assertAlmostEqual(western_aspects(359,1,3)[0]['strength'],1/3)
        self.assertEqual(western_aspects(0,180,0)[0]['strength'],1.0)
        self.assertEqual(western_aspects(0,45,3),[])
        self.assertEqual(sidereal_classification(24,24)['nakshatra'],'Ashwini')
        self.assertEqual(sidereal_classification(23,24)['nakshatra'],'Revati')
        self.assertEqual(sidereal_classification(24+10,24)['pada'],4)
        self.assertEqual(sidereal_classification(24+40,24)['nakshatra_index'],4)

    def test_aryaminus_reference(self):
        ref=json.loads((ROOT/'research/evidence/lunar-reference-comparison.json').read_text())
        r=compare_reference(ref)
        self.assertEqual(r['count'],17)
        self.assertEqual(r['within_15_minutes'],17)
        self.assertGreater(r['max_absolute_error_minutes'],1)
        self.assertLess(r['max_absolute_error_minutes'],15)


    def test_aryaminus_reference_scope_follows_actual_input(self):
        record={'reference_current':['https://aa.usno.navy.mil/calculated/moon/phases?year=2026'],
                'recent':[{'reference_utc':'2026-11-24T14:53:00Z','phase_deg':180},
                          {'reference_utc':'2026-11-09T07:02:00Z','phase_deg':0},
                          {'reference_utc':'2026-11-17T11:48:00Z','phase_deg':90}]}
        r=compare_reference(record)
        self.assertEqual(r['count'],3)
        self.assertEqual(r['reference_start_utc'],'2026-11-09T07:02:00+00:00')
        self.assertEqual(r['reference_end_utc'],'2026-11-24T14:53:00+00:00')
        self.assertNotIn('2024',r['scope'])
        self.assertEqual(r['within_15_minutes'],3)
        self.assertIn('no general',r['scope'])


class DataTests(unittest.TestCase):
    def test_snapshot_without_ayanamsha_and_with(self):
        r={'timestamp':'2024-01-01T00:00:00Z','source':'synthetic fixture','coordinate_frame':FRAME,'tropical_longitudes':{'Sun':24,'Moon':114}}
        a=snapshot(r);self.assertIsNone(a['vedic']['sidereal_positions']);self.assertEqual(a['vedic']['instantaneous_tithi'],8)
        self.assertEqual(a['western']['major_aspects'][0]['aspect'],'square')
        with self.assertRaises(ValueError):snapshot({**r,'ayanamsha_deg':24})
        b=snapshot({**r,'ayanamsha_deg':24,'ayanamsha_convention':'fixture only'})
        self.assertEqual(b['vedic']['sidereal_positions']['sun']['nakshatra'],'Ashwini')
        self.assertEqual(b['shared_lunar_geometry'],a['shared_lunar_geometry'])
        with self.assertRaises(ValueError):snapshot(r,float('nan'))

    def test_calendar_crypto_gap_and_cutoff(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.csv';p.write_text('session_date,close\n2024-03-08,100\n2024-03-09,101\n2024-03-10,102\n')
            rows,receipt=normalize_sessions(p,'24/7','23:59')
            self.assertEqual(receipt['matched_sessions'],3);self.assertEqual(rows[-1][0],'2024-03-10T23:59:00+00:00')
            with self.assertRaises(ValueError):normalize_sessions(p,'24/7','12')
            p.write_text('session_date,close\n2024-03-08,100\n2024-03-10,102\n')
            with self.assertRaisesRegex(ValueError,'calendar mismatch'):normalize_sessions(p,'24/7','23:59')

    @unittest.skipUnless(importlib.util.find_spec('exchange_calendars'),'optional calendar package unavailable')
    def test_exchange_dst_and_coverage(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.csv';p.write_text('session_date,close\n2024-03-08,100\n2024-03-11,101\n2024-03-12,102\n')
            rows,r=normalize_sessions(p,'XNYS');self.assertEqual(r['matched_sessions'],3)
            self.assertTrue(rows[0][0].endswith('21:00:00+00:00'));self.assertTrue(rows[1][0].endswith('20:00:00+00:00'))
            p.write_text('session_date,close\n2024-03-08,100\n2024-03-12,102\n')
            with self.assertRaisesRegex(ValueError,'calendar mismatch'):normalize_sessions(p,'XNYS')

    def test_point_in_time_alignment(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'c.csv';p.write_text('feature,available_at,value\nrate,2024-01-01T00:00:00Z,1\nrate,2024-01-02T21:00:00Z,2\nrate,2024-01-03T20:59:00Z,3\n')
            times=list(map(timestamp,['2024-01-01T21:00:00Z','2024-01-02T21:00:00Z','2024-01-03T21:00:00Z']))
            self.assertEqual(align_controls(p,times,timestamp),(['rate'],[[1],[1],[3]]))
            with self.assertRaisesRegex(ValueError,'no earlier release'):align_controls(p,[timestamp('2023-12-31T00:00:00Z')],timestamp)
            p.write_text(p.read_text()+'rate,2024-01-02T21:00:00Z,4\n')
            with self.assertRaisesRegex(ValueError,'duplicate release'):align_controls(p,times,timestamp)

    def test_controls_split_and_receipt_integration(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);p,e,m=demo_inputs(d);c=d/'c.csv';r=d/'r.json'
            times=[x[0] for x in read_rows(p,['close'])]
            c.write_text('feature,available_at,value\nregime,2015-12-01T00:00:00Z,1\nregime,2019-01-01T00:00:00Z,2\n')
            manifest=json.loads(m.read_text());manifest.update({'controls_source':'synthetic','controls_policy':'first-known synthetic release'});m.write_text(json.dumps(manifest))
            r.write_text(json.dumps({'output_sha256':sha(p),'matched_sessions':len(times),'scope':'test receipt only'}))
            split=times[1900].isoformat();report=run(p,e,m,c,split,r)
            self.assertEqual(report['control_features'],['regime']);self.assertEqual(report['sample']['holdout_start'],split)
            self.assertEqual(report['split_policy'],'explicit-session');self.assertEqual(report['data_sha256']['calendar_receipt'],sha(r))
            # Future release cannot change the model results.
            with c.open('a') as f:f.write('regime,2030-01-01T00:00:00Z,999\n')
            self.assertEqual(report['models'],run(p,e,m,c,split,r)['models'])
            with self.assertRaisesRegex(ValueError,'split-at'):run(p,e,m,c,'2024-01-01T00:00:00Z',r)
            r.write_text('{}')
            with self.assertRaisesRegex(ValueError,'calendar receipt'):run(p,e,m,c,split,r)

    def test_positive_and_null_control(self):
        with tempfile.TemporaryDirectory() as d:
            a=run(*demo_inputs(d));b=run(*demo_inputs(d,'positive'))
            self.assertLess(a['models']['return']['relative_improvement'],0)
            self.assertGreater(b['models']['return']['relative_improvement'],0.1)
            self.assertEqual(b['evidence_status'],'software-probe-only')
            self.assertEqual(a['sample'],b['sample'])
            self.assertEqual(set(a['hermetic_descriptive_event_studies']['phases']),{'0','90','180','270'})
            self.assertEqual(set(a['hermetic_descriptive_event_studies']['phases']['0']),{'1','5','20'})

if __name__=='__main__':unittest.main()
