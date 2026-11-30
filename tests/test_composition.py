import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/astrofinancial-sensemaking'
sys.path.insert(0, str(SKILL / 'scripts'))
from astrofinancial.composition import plan, reconcile, REVISIONS


def request(**overrides):
    r = json.loads((SKILL / 'assets/composition-request.json').read_text())
    r.update(overrides)
    return r


def receipt(p, role, route, status, sources=None, gaps=None, **kwargs):
    return {'plan_id':p['plan_id'],'role':role,'route':route,'status':status,
            'sources':sources or [],'gaps':gaps or [],**kwargs}


class CompositionTests(unittest.TestCase):
    def test_qualitative_scope_does_not_force_backtest(self):
        p=plan(request(capabilities={'verified_geometry':True,'financial_observations':True}))
        self.assertEqual(p['routes']['empirical']['primary'],'not-requested')
        for role in ('astronomy','western','vedic','finance'):
            self.assertEqual(p['routes'][role]['primary'],'bundled')
        self.assertEqual(reconcile(p,[])['empirical_status'],'not-requested')

    def test_missing_geometry_does_not_block_finance(self):
        p=plan(request(capabilities={'financial_observations':True}))
        self.assertEqual(p['routes']['finance']['primary'],'bundled')
        self.assertEqual(p['routes']['western']['primary'],'degraded')
        self.assertEqual(p['routes']['vedic']['primary'],'degraded')
        r=reconcile(p,[receipt(p,'finance','bundled','complete',['fictional fixture'])])
        self.assertEqual(r['branches']['finance']['status'],'complete')
        self.assertEqual(r['branches']['vedic']['status'],'not-evaluable')

    def test_source_access_can_enable_financial_retrieval(self):
        p=plan(request(capabilities={"financial_source_access":True}))
        self.assertEqual(p["routes"]["finance"]["primary"],"bundled")
        self.assertEqual(reconcile(p,[])["branches"]["finance"]["status"],"not-evaluable")

    def test_empirical_requested_requires_all_inputs(self):
        p=plan(request(mode='hypothesis-test'))
        self.assertEqual(p['routes']['empirical']['primary'],'degraded')
        self.assertEqual(len(p['routes']['empirical']['requires']),3)
        self.assertEqual(reconcile(p,[])['empirical_status'],'not-evaluable')
        p=plan(request(mode='hypothesis-test',capabilities={'numerical_runtime':True,'aligned_research_inputs':True,'research_protocol_frozen':True}))
        self.assertEqual(p['routes']['empirical']['primary'],'bundled')

    def test_optional_route_and_fallback(self):
        caps={'verified_geometry':True,'financial_observations':True}
        upstream={'wvanderen':{'revision':REVISIONS['wvanderen'],'invocable':True,'data_permitted':True}}
        p=plan(request(capabilities=caps,upstreams=upstream))
        self.assertEqual(p['routes']['western']['upstream'],'wvanderen')
        self.assertEqual(p['routes']['vedic']['primary'],'bundled')
        fallback=receipt(p,'western','bundled','partial',['fictional source'],['upstream unavailable'])
        self.assertEqual(reconcile(p,[fallback])['branches']['western']['route'],'bundled')
        good=receipt(p,'western','optional-upstream','complete',['fictional source'],upstream='wvanderen',revision=REVISIONS['wvanderen'])
        self.assertEqual(reconcile(p,[good])['branches']['western']['status'],'complete')
        with self.assertRaises(ValueError):reconcile(p,[{**good,'revision':'different'}])
        for change in ({'data_permitted':False},{'invocable':False},{'revision':'different'}):
            bad={'wvanderen':{**upstream['wvanderen'],**change}}
            self.assertEqual(plan(request(capabilities=caps,upstreams=bad))['routes']['western']['primary'],'bundled')

    def test_missing_geometry_upstream_requires_reroute(self):
        upstream={'openephemeris':{'revision':REVISIONS['openephemeris'],'invocable':True,'data_permitted':True}}
        p=plan(request(upstreams=upstream))
        self.assertEqual(p['routes']['astronomy']['primary'],'optional-upstream')
        self.assertEqual(p['routes']['western']['primary'],'degraded')
        q=plan(request(upstreams=upstream,capabilities={'verified_geometry':True}))
        self.assertNotEqual(p['plan_id'],q['plan_id'])
        self.assertEqual(q['routes']['western']['primary'],'bundled')

    def test_fail_closed_receipts(self):
        p=plan(request()); bad=receipt(p,'western','degraded','complete',['invented'])
        with self.assertRaises(ValueError):reconcile(p,[bad])
        partial=receipt(p,'western','degraded','partial',[],['geometry missing'])
        for receipts in ([partial,partial],[{**partial,'gaps':[]}],[{**partial,'plan_id':'bad'}],[{**partial,'route':'bundled'}]):
            with self.assertRaises(ValueError):reconcile(p,receipts)
        changed=copy.deepcopy(p); changed['scope']['instrument']='other'
        with self.assertRaises(ValueError):reconcile(changed,[])
        with self.assertRaises(ValueError):plan(request(as_of='2026-01-01'))
        with self.assertRaises(ValueError):plan(request(capabilities={'verified_geometry':'yes'}))

    def test_standard_library_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp); p=tmp/'plan.json';r=tmp/'receipts.json';o=tmp/'handoff.json'
            command=[sys.executable,'-S',str(SKILL/'scripts/compose.py')]
            subprocess.run(command+['plan','--request',str(SKILL/'assets/composition-request.json'),'--output',str(p)],check=True)
            r.write_text('[]')
            subprocess.run(command+['reconcile','--plan',str(p),'--receipts',str(r),'--output',str(o)],check=True)
            self.assertEqual(json.loads(o.read_text())['empirical_status'],'not-requested')

if __name__=='__main__':unittest.main()
