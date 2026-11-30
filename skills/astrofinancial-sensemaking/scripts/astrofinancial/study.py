"""Single-instrument, close-to-next-close exploratory evaluation."""
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from .astronomy import lunar_features, crossed
from . import __version__
from .events import lunar_event_report
from .controls import align_controls

FRAME = 'geocentric apparent ecliptic of date'
REQUIRED = ('instrument', 'market_source', 'ephemeris_source', 'coordinate_frame',
            'price_policy', 'session_calendar', 'data_class', 'usage_rights')


def timestamp(s):
    d = datetime.fromisoformat(s.replace('Z', '+00:00'))
    if d.tzinfo is None or d.utcoffset() is None:
        raise ValueError('timezone-aware timestamp required')
    return d.astimezone(timezone.utc)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_rows(path, columns):
    with open(path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if not set(('timestamp', *columns)).issubset(reader.fieldnames or []):
            raise ValueError(f'missing required fields in {path}')
        result = [(timestamp(r['timestamp']), *[float(r[c]) for c in columns]) for r in reader]
    if not result or any(a[0] >= b[0] for a,b in zip(result,result[1:])):
        raise ValueError('timestamps must be unique and strictly increasing')
    if any(not all(math.isfinite(v) for v in r[1:]) for r in result):
        raise ValueError('nonfinite numeric value')
    return result


def validate_manifest(m):
    if any(not isinstance(m.get(k), str) or not m[k].strip() for k in REQUIRED):
        raise ValueError('missing provenance fields')
    if m.get('coordinate_frame') != FRAME or m.get('coverage_reviewed') is not True:
        raise ValueError('matched coordinate frame and reviewed calendar coverage required')
    if m['data_class'] not in ('synthetic','real'):
        raise ValueError('data_class must be synthetic or real')
    return m


def fit_predict(x, y, xt):
    import numpy as np
    if x.shape[1] == 0:
        return np.full(len(xt), y.mean())
    mean, scale = x.mean(0), x.std(0)
    scale = np.where(scale > 1e-12, scale, 1.0)
    z, zt = (x-mean)/scale, (xt-mean)/scale
    # Center the outcome and do not penalize the intercept.
    beta = np.linalg.solve(z.T @ z + np.eye(z.shape[1]), z.T @ (y-y.mean()))
    return y.mean() + zt @ beta


def block_interval(difference, seed=7129, block=10, repeats=1000):
    import numpy as np
    rng = np.random.default_rng(seed)
    n = len(difference)
    starts = rng.integers(0, n, size=(repeats, (n+block-1)//block))
    indexes = (starts[:,:,None] + np.arange(block)) % n
    means = difference[indexes.reshape(repeats,-1)[:,:n]].mean(1)
    return [float(v) for v in np.quantile(means, [0.0125, 0.9875])]


def run(market, ephemeris, manifest, controls=None, split_at=None, calendar_receipt=None):
    import numpy as np
    m = validate_manifest(json.loads(Path(manifest).read_text(encoding='utf-8')))
    p = read_rows(market, ['close'])
    calendar_check=None
    if calendar_receipt is not None:
        calendar_check=json.loads(Path(calendar_receipt).read_text(encoding='utf-8'))
        if calendar_check.get('output_sha256')!=sha(market) or calendar_check.get('matched_sessions')!=len(p):
            raise ValueError('calendar receipt does not match market bytes and session count')
    e = read_rows(ephemeris, ['sun_deg','moon_deg'])
    if [r[0] for r in p] != [r[0] for r in e]:
        raise ValueError('market and ephemeris timestamp sets must match exactly')
    if any(r[1] <= 0 for r in p):
        raise ValueError('close must be positive')
    if any((b[0]-a[0]).total_seconds() > 7*86400 for a,b in zip(p,p[1:])):
        raise ValueError('observation gap exceeds seven days; crossing inference not qualified')
    control_names=[]; control_rows=[[] for _ in p]
    if controls is not None:
        for key in ('controls_source','controls_policy'):
            if not isinstance(m.get(key),str) or not m[key].strip():
                raise ValueError(f'missing {key} provenance')
        control_names,control_rows=align_controls(controls,[r[0] for r in p],timestamp)
    f = [lunar_features(r[1],r[2]) for r in e]
    phases = [r['elongation_deg'] for r in f]
    events = {str(b): [False]+[crossed(a,c,b) for a,c in zip(phases,phases[1:])] for b in (0,180)}
    # Market features only use information available by close t.
    returns = np.diff(np.log([r[1] for r in p]), prepend=np.nan)
    rows=[]; targets=[]; dates=[]; event_idx=[]
    for i in range(20,len(p)-1):
        dt=p[i][0]
        # UTC weekday and season are explicit proxies; not exchange-local in all markets.
        year_angle=2*math.pi*(dt.timetuple().tm_yday-1)/365.2425
        fc=[returns[i], np.mean(np.abs(returns[i-19:i+1])), np.sum(returns[i-4:i+1]),
            *[float(dt.weekday()==k) for k in range(6)], math.sin(year_angle), math.cos(year_angle)]
        wc=[f[i]['phase_sin'],f[i]['phase_cos']]
        vc=[float(f[i]['tithi']==k) for k in range(1,30)]
        rows.append(fc+wc+vc+control_rows[i]);targets.append(returns[i+1]);dates.append(dt.isoformat());event_idx.append(i)
    x=np.array(rows); y=np.array(targets)
    n=len(y); split=int(n*0.7)
    if split_at is not None:
        cutoff=timestamp(split_at)
        if cutoff not in [p[i][0] for i in event_idx]:
            raise ValueError('split-at must equal a usable session close')
        split=[p[i][0] for i in event_idx].index(cutoff)
    if n<240 or n-split<60 or split-1<120:
        raise ValueError('need >=240 usable rows, >=120 training and >=60 holdout rows; not a statistical power guarantee')
    train=slice(None,split-1); hold=slice(split,None)
    cols={'mean':[], 'F':list(range(11)), 'W':[11,12], 'V':list(range(13,42)),
          'C':list(range(3,11)), 'P':list(range(3)), 'WV':list(range(11,42)), 'FW':list(range(13)), 'FV':list(range(11))+list(range(13,42)), 'FWV':list(range(42))}
    if control_names:
        extra=list(range(42,42+len(control_names)))
        for name in ('F','FW','FV','FWV'):
            cols[name]+=extra
    metrics={}
    for label, outcome in [('return',y),('absolute_return',np.abs(y))]:
        errors={}
        for k,c in cols.items():
            pred=fit_predict(x[train][:,c],outcome[train],x[hold][:,c])
            errors[k]=(outcome[hold]-pred)**2
        d=errors['F']-errors['FWV']
        base=float(errors['F'].mean())
        metrics[label]={'holdout_mse':{k:float(v.mean()) for k,v in errors.items()},
                        'F_minus_FWV_mse':float(d.mean()),
                        'relative_improvement':float(d.mean()/base) if base>0 else None,
                        'paired_block_bootstrap_interval_97_5':block_interval(d),
                        'exploratory_block_sensitivity':{str(b):block_interval(d,block=b) for b in (5,20)}}
    es={}
    for b,flags in events.items():
        mask=np.array([flags[i] for i in event_idx[split:]],dtype=bool)
        yes=y[hold][mask]; no=y[hold][~mask]
        es[b]={'event_count':int(mask.sum()),'other_count':int((~mask).sum()),
               'event_mean_next_log_return':float(yes.mean()) if len(yes) else None,
               'other_mean_next_log_return':float(no.mean()) if len(no) else None,
               'difference':float(yes.mean()-no.mean()) if len(yes) and len(no) else None}
    return {'version':__version__,'manifest':m,'data_sha256':{'market':sha(market),'ephemeris':sha(ephemeris),'manifest':sha(manifest),**({'controls':sha(controls)} if controls is not None else {}),**({'calendar_receipt':sha(calendar_receipt)} if calendar_receipt is not None else {})},
            'evidence_status':'software-probe-only' if m['data_class']=='synthetic' else 'exploratory-only',
            'sample':{'raw_sessions':len(p),'usable':n,'training':split-1,'purged':1,'holdout':n-split,'train_end':dates[split-2],'holdout_start':dates[split],'holdout_end':dates[-1]},
            'models':metrics,'calendar_receipt':calendar_check,'control_features':control_names,'split_policy':'explicit-session' if split_at is not None else '70-percent-chronological','descriptive_crossing_studies':es,
            'hermetic_descriptive_event_studies':lunar_event_report(p,e,event_idx[split]),
            'limitations':['One instrument; no investment strategy. Optional controls rely on preparer-asserted release times and vintages.', 'UTC calendar proxies; an optional matching normalization receipt checks the supplied range, not independent market data authenticity.', 'W and V encode the same lunar geometry.', 'Held-out evaluation is not preregistered; exploratory intervals use fixed circular blocks.', 'No causal or trading inference; absolute return is a noisy volatility proxy.', 'No transaction costs, survivorship correction or independent replication.']}
