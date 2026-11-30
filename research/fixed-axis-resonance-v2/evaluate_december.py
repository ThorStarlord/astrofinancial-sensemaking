"""Evaluate frozen December 2026 exposures on permitted, reviewed local data."""
import argparse
import csv
import hashlib
import json
import math
from datetime import date, datetime
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

ASSETS = ('BBAS3', 'PETR4', 'IBOV')
CATEGORIES = ('nonfixed', 'fixed-only', 'cyclical-only', 'structural-only', 'both')
CALENDAR_SHA1 = 'c4b09981f72d325100bec62cc540acca6e63b29f'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def evaluate(market, manifest, calendar):
    raw = Path(calendar).read_bytes()
    if hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() != CALENDAR_SHA1:
        raise ValueError('frozen calendar bytes changed')
    cal = json.loads(raw)
    m = json.loads(Path(manifest).read_text(encoding='utf-8'))
    for key in ('market_source', 'price_policy', 'usage_rights', 'session_calendar', 'corporate_action_review'):
        if not isinstance(m.get(key), str) or not m[key].strip() or 'REPLACE' in m[key]:
            raise ValueError('missing reviewed provenance: ' + key)
    if m.get('coverage_reviewed') is not True or m.get('data_class') not in ('real', 'synthetic'):
        raise ValueError('reviewed coverage and data class required')
    expected = m.get('reviewed_session_dates')
    if not isinstance(expected, list) or len(expected) != len(cal['session_days']) + 10:
        raise ValueError('require exactly five reviewed sessions before and after December')
    dates = [date.fromisoformat(d) for d in expected]
    if dates != sorted(set(dates)) or dates[4] >= date(2026,12,1) or dates[-5] <= date(2026,12,31):
        raise ValueError('invalid ordered context sessions')
    if dates[5:-5] != [date(2026,12,d) for d in cal['session_days']]:
        raise ValueError('reviewed calendar differs from frozen December; retain and reconcile separately')
    zone = ZoneInfo(cal['timezone'])
    prices = {a: [] for a in ASSETS}
    observed = []
    with Path(market).open(newline='', encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            t = datetime.fromisoformat(row['timestamp'])
            if t.utcoffset() is None:
                raise ValueError('timestamp needs offset')
            t = t.astimezone(zone)
            if date(2026,12,1) <= t.date() <= date(2026,12,31) and t.strftime('%H:%M:%S') != '18:00:00':
                raise ValueError('December scheduled close mismatch')
            observed.append(t.date())
            for a in ASSETS:
                value = float(row[a])
                if not math.isfinite(value) or value <= 0:
                    raise ValueError('invalid close')
                prices[a].append(value)
    if observed != dates:
        raise ValueError('missing, duplicate, unexpected or unordered sessions')
    idx = {d.day: i for i, d in enumerate(dates) if d.year == 2026 and d.month == 12}
    metrics = {}
    for a in ASSETS:
        p = prices[a]
        metrics[a] = {}
        for day, i in idx.items():
            r = math.log(p[i]/p[i-1])
            market_r = math.log(prices['IBOV'][i]/prices['IBOV'][i-1])
            metrics[a][day] = {'peak': float(p[i] > max(p[i-5:i]+p[i+1:i+6])), 'absolute_return': abs(r), 'signed_return': r, 'absolute_index_excess': abs(r-market_r)}
    out = {}
    for a in ASSETS:
        out[a] = {}
        def group(days):
            return {'n':len(days), **{k:mean(metrics[a][d][k] for d in days) if days else None for k in ('peak','absolute_return','signed_return','absolute_index_excess')}}
        for frame, groups in cal['frames'].items():
            fixed = sorted(set(cal['session_days']) - set(groups['nonfixed']))
            f, n = group(fixed), group(groups['nonfixed'])
            out[a][frame] = {'fixed':f,'nonfixed':n,'fixed_minus_nonfixed':{k:f[k]-n[k] if f[k] is not None and n[k] is not None else None for k in ('peak','absolute_return','signed_return','absolute_index_excess')},'descriptive_groups':{k:group(groups[k]) for k in (*CATEGORIES,'taurus-scorpio','leo-aquarius','midpoint_5deg')}}
    return {'protocol':cal['protocol'],'data_class':m['data_class'],'evidence_status':'software-probe-only' if m['data_class']=='synthetic' else 'prospective-descriptive-only','hashes':{'market':digest(market),'manifest':digest(manifest),'calendar':digest(calendar),'runner':digest(__file__)},'results':out,'limits':['One month; very sparse subgroups; no significance tests or independent replication.','Centered peak labels need five future sessions, never contemporaneous features.','IBOV comparison is descriptive, not a risk-adjusted model.','Actual macro releases and corporate events require separate reconciliation; no causal attribution or trading recommendation.']}


def main():
    p=argparse.ArgumentParser()
    for name in ('market','manifest','calendar','output'):
        p.add_argument('--'+name,required=True)
    a=p.parse_args()
    Path(a.output).write_text(json.dumps(evaluate(a.market,a.manifest,a.calendar),indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
