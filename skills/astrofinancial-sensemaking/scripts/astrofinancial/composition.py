"""Portable route planning and branch receipt checks; never invokes upstreams."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

MODES = ('integrated', 'historical', 'prospective', 'corporate', 'cross-market',
         'hypothesis-test', 'discovery', 'retrospective', 'methodology')
CAPABILITIES = ('verified_geometry', 'financial_observations', 'financial_source_access', 'numerical_runtime',
                'aligned_research_inputs', 'research_protocol_frozen')
# These are source-inspected candidates, not an installed-tool registry.
UPSTREAMS = {
    'astronomy': ('openephemeris',),
    'western': ('wvanderen', 'aryaminus'),
    'vedic': ('aryaminus', 'astro-ascendant'),
    'finance': ('tradermonty-market',),
    'empirical': ('financial-astrology-pattern-search',),
}
REVISIONS = {
    'openephemeris': '47895e9c5519cf3304cde96a6351c51354076ca3',
    'wvanderen': 'a9339b3c7151313530aa5002572c6612a2cfd59f',
    'aryaminus': '82df4c1c285cb470625373a716bab86c343e4b6e',
    'astro-ascendant': 'e6ba6ef39b66e0b2949e3593eb2cd99461a8bab9',
    'tradermonty-market': '7dbb808417af25a379027cb43231418effe8f4cd',
    'financial-astrology-pattern-search': '6f60db6be046f4c39bc9127080ab60a17370c432',
}


def _required_text(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{key} must be nonempty text')
    return value


def _utc(text):
    value = datetime.fromisoformat(text.replace('Z', '+00:00'))
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError('as_of requires explicit UTC offset')
    return text


def plan(request):
    """Plan from explicitly declared host capabilities; do not attest to them."""
    if not isinstance(request, dict):
        raise ValueError('request must be an object')
    mode = _required_text(request, 'mode')
    if mode not in MODES:
        raise ValueError(f'unknown mode: {mode}')
    scope = {'mode': mode, 'instrument': _required_text(request, 'instrument'),
             'as_of': _utc(_required_text(request, 'as_of')),
             'horizon': _required_text(request, 'horizon')}
    caps = request.get('capabilities', {})
    if not isinstance(caps, dict) or any(k not in CAPABILITIES or type(v) is not bool for k, v in caps.items()):
        raise ValueError('capabilities must contain only known boolean flags')
    empirical = request.get('empirical_requested', False)
    if type(empirical) is not bool:
        raise ValueError('empirical_requested must be boolean')
    empirical = empirical or mode == 'hypothesis-test'
    # Only prefer upstreams whose actual invocation and permission were verified
    # by the host and whose revision matches our reviewed candidate. No network.
    declared = request.get('upstreams', {})
    if not isinstance(declared, dict):
        raise ValueError('upstreams must be an object')
    for key, entry in declared.items():
        if key not in REVISIONS or not isinstance(entry, dict) or set(entry) != {'revision', 'invocable', 'data_permitted'}:
            raise ValueError('invalid upstream declaration')
        if not isinstance(entry['revision'], str) or any(type(entry[k]) is not bool for k in ('invocable','data_permitted')):
            raise ValueError('invalid upstream declaration types')
    def optional(role):
        return next((k for k in UPSTREAMS[role] if k in declared and declared[k]['revision'] == REVISIONS[k]
                     and declared[k]['invocable'] and declared[k]['data_permitted']), None)
    routes = {}
    def choose(role, ready, fallback, missing):
        upstream = optional(role) if ready else None
        routes[role] = {'primary': 'optional-upstream' if upstream else ('bundled' if ready else 'degraded'),
                        'upstream': upstream, 'revision': REVISIONS.get(upstream),
                        'fallback': fallback if ready else missing,
                        'requires': [] if ready else [missing]}
    geo = caps.get('verified_geometry', False)
    if geo:
        choose('astronomy', True, 'inspect supplied geometry and conventions', '')
        # Do not send supplied coordinates externally just to calculate them again.
        routes['astronomy'].update(primary='bundled', upstream=None, revision=None)
    elif optional('astronomy'):
        choose('astronomy', True, 'request supplied geometry; mark unavailable if absent', '')
    else:
        choose('astronomy', False, '', 'verified geometry or qualified calculation tool')
    for role in ('western','vedic'):
        choose(role, geo, 'bundled source-linked interpretation within supplied geometry scope',
               'verified geometry; reroute after astronomy returns and is checked')
    choose('finance', bool(caps.get('financial_observations') or caps.get('financial_source_access') or optional('finance')), 'collect or inspect source-dated observations with independent bundled financial workflow',
           'source-dated financial observations; return research questions, not invented facts')
    if not empirical:
        routes['empirical'] = {'primary':'not-requested','upstream':None,'revision':None,
                               'fallback':'retain testable hypotheses; no mandatory study', 'requires':[]}
    else:
        missing = [k for k in ('numerical_runtime','aligned_research_inputs','research_protocol_frozen') if not caps.get(k,False)]
        choose('empirical', not missing, 'bundled study; external result requires equivalent evidence checks',
               'missing: ' + ', '.join(missing) if missing else '')
        routes['empirical']['requires'] = missing
    body = {'scope':scope, 'empirical_requested':empirical, 'routes':routes,
            'status':'planning-only; host declarations are not verification'}
    body['plan_id'] = hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return body


def reconcile(planned, receipts):
    """Check that branch handoffs match the plan, without validating their truth."""
    if not isinstance(planned, dict) or 'plan_id' not in planned:
        raise ValueError('plan_id required')
    body = {k:v for k,v in planned.items() if k != 'plan_id'}
    if hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':')).encode()).hexdigest() != planned['plan_id']:
        raise ValueError('plan digest mismatch')
    if not isinstance(receipts, list):
        raise ValueError('receipts must be a list')
    seen = {}
    for r in receipts:
        if not isinstance(r,dict) or r.get('plan_id') != planned['plan_id']:
            raise ValueError('receipt plan_id mismatch')
        role = r.get('role')
        if role not in planned['routes'] or role in seen:
            raise ValueError('unknown or duplicate branch')
        route = planned['routes'][role]
        used = r.get('route')
        if used not in {route['primary'], 'degraded'} | ({'bundled'} if route['primary']=='optional-upstream' else set()):
            raise ValueError('receipt route differs from plan; reroute if availability changed')
        if used == 'optional-upstream' and (r.get('upstream') != route['upstream'] or r.get('revision') != route['revision']):
            raise ValueError('upstream identity or revision mismatch')
        status = r.get('status')
        if status not in ('complete','partial','not-evaluable','not-requested'):
            raise ValueError('invalid branch status')
        if (route['primary']=='not-requested') != (status=='not-requested'):
            raise ValueError('not-requested status disagrees with plan')
        if (used=='degraded' or used=='not-requested') and status=='complete':
            raise ValueError('degraded route cannot claim complete result')
        sources, gaps = r.get('sources',[]), r.get('gaps',[])
        for value in (sources,gaps):
            if not isinstance(value,list) or any(not isinstance(x,str) or not x.strip() for x in value):
                raise ValueError('sources and gaps must be lists of nonempty text')
        if status=='complete' and (not sources or gaps):
            raise ValueError('complete receipt needs sources and no unresolved branch gaps')
        if status in ('partial','not-evaluable') and not gaps:
            raise ValueError('incomplete receipt must identify gaps')
        seen[role] = {'status':status, 'route':used, 'sources':sources, 'gaps':gaps}
    for role, route in planned['routes'].items():
        if role not in seen:
            seen[role] = {'status':'not-requested' if route['primary']=='not-requested' else 'not-evaluable',
                          'route':'not-returned', 'sources':[], 'gaps':[] if route['primary']=='not-requested' else ['no branch receipt']}
    return {'plan_id':planned['plan_id'],'scope':planned['scope'],'branches':seen,
            'empirical_status':seen['empirical']['status'],
            'status':'handoff structure checked; findings and evidence still require agent review'}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command', required=True)
    p=sub.add_parser('plan');p.add_argument('--request',required=True);p.add_argument('--output',required=True)
    p=sub.add_parser('reconcile');p.add_argument('--plan',required=True);p.add_argument('--receipts',required=True);p.add_argument('--output',required=True)
    a=parser.parse_args(argv)
    def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
    result=plan(read(a.request)) if a.command=='plan' else reconcile(read(a.plan),read(a.receipts))
    Path(a.output).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    return 0
