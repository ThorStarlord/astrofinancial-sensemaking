"""Bounded BBAS3/PETR4 2024-25 exploratory study; no data acquisition."""
import argparse
import csv
import json
import math
import tempfile
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

import exchange_calendars as xc
import numpy as np
from astrofinancial import __version__ as skill_version
from astrofinancial.study import FRAME, read_rows, sha, fit_predict, timestamp
from astrofinancial.controls import align_controls

ASSETS = ('BBAS3', 'PETR4')
START, END = '2024-01-02', '2025-12-30'
ZONE = ZoneInfo('America/Sao_Paulo')
RADIUS = 5


def expected_times():
    # Calendar supplies session dates ONLY; B3 circulars supply close regimes.
    days = xc.get_calendar('BVMF').sessions_in_range(START, END)
    return [datetime.combine(d.date(), time(17 if ('2024-03-11' <= str(d.date()) < '2024-11-04' or '2025-03-10' <= str(d.date()) < '2025-11-03') else 18), ZONE) for d in days]


def modality(deg):
    return np.floor(np.asarray(deg) / 30).astype(int) % 3  # 0 cardinal, 1 fixed, 2 mutable


def axis_distance(deg):
    return np.abs((np.asarray(deg) - 45 + 45) % 90 - 45)


def extremum(p, j):
    neighbors = np.r_[p[j-RADIUS:j], p[j+1:j+RADIUS+1]]
    return float(p[j] > neighbors.max()), float(p[j] < neighbors.min())


def phase_features(sun, moon):
    elong = (moon-sun) % 360
    angle = np.deg2rad(elong)
    tithi = np.floor(elong/12).astype(int) + 1
    return np.column_stack([np.sin(angle), np.cos(angle), *[(tithi==k).astype(float) for k in range(1,30)]])


def compare(base, extra, y, train, hold, binary):
    pred = fit_predict(base[train], y[train], base[hold])
    aug = np.column_stack([base, extra])
    alt = fit_predict(aug[train], y[train], aug[hold])
    if binary:
        pred, alt = np.clip(pred, 0, 1), np.clip(alt, 0, 1)
    a, b = (y[hold]-pred)**2, (y[hold]-alt)**2
    diff = a-b
    # Identical block starts across comparisons; exploratory simultaneous family of eight.
    rng = np.random.default_rng(7129)
    block, n = 10, len(diff)
    starts = rng.integers(0, n, size=(4000, (n+block-1)//block))
    inds = ((starts[:,:,None]+np.arange(block)) % n).reshape(4000,-1)[:,:n]
    means = diff[inds].mean(1)
    rel = float(diff.mean()/a.mean()) if a.mean()>0 else None
    return {'baseline_loss':float(a.mean()), 'augmented_loss':float(b.mean()), 'relative_improvement':rel,
            'exploratory_interval_99_375':np.quantile(means,[.003125,.996875]).tolist(),
            'meets_5pct_loss_threshold':rel is not None and rel>=.05}


def run(market, ephemeris, manifest, controls=None):
    if skill_version != '0.3.0':
        raise ValueError('requires installed Astrofinancial Sensemaking 0.3.0; requalify other versions')
    m=json.loads(Path(manifest).read_text())
    for key in ('market_source','ephemeris_source','price_policy','session_calendar','usage_rights','data_class','sidereal_convention','coordinate_frame'):
        if not isinstance(m.get(key),str) or not m[key].strip(): raise ValueError('missing '+key)
    if m['coordinate_frame']!=FRAME or m['sidereal_convention']!='Lahiri' or m.get('coverage_reviewed') is not True or m['data_class'] not in ('real','synthetic'):
        raise ValueError('require declared frame, Lahiri, reviewed coverage and real/synthetic class')
    p=read_rows(market,[*ASSETS,'IBOV']); e=read_rows(ephemeris,['sun_deg','moon_deg','moon_lahiri_deg'])
    times=[r[0] for r in p]
    if times!=[r[0] for r in e] or times!=expected_times(): raise ValueError('exact reviewed B3 close timestamps required for all 2024-25 sessions')
    prices=np.array([r[1:] for r in p]); sky=np.array([r[1:] for r in e])
    if (prices<=0).any() or (sky<0).any() or (sky>=360).any(): raise ValueError('invalid prices or longitudes')
    offsets=(sky[:,1]-sky[:,2])%360
    if not ((offsets>24)&(offsets<25)).all(): raise ValueError('Lahiri offset sanity check failed; not a convention certificate')
    cn=[]; cv=np.empty((len(p),0))
    if controls:
        if not m.get('controls_source') or not m.get('controls_policy'): raise ValueError('missing release-time control provenance')
        cn, cv=align_controls(controls,times,timestamp); cv=np.asarray(cv)
    ret=np.diff(np.log(prices),axis=0,prepend=np.nan)
    rows=np.arange(20,len(p)-RADIUS-1); j=rows+1
    split=int(.7*len(rows)); train=slice(None,split-(RADIUS+1)); hold=slice(split,None)
    if len(rows)<240 or split-(RADIUS+1)<120 or len(rows)-split<60: raise ValueError('insufficient usable sessions')
    assert rows[split-RADIUS-2]+RADIUS+1 < rows[split]
    ph=phase_features(sky[:,0],sky[:,1]); mods={'tropical':modality(sky[j,1]),'lahiri':modality(sky[j,2])}
    result={}
    for k, asset in enumerate(ASSETS):
        yr=np.array([2*math.pi*(times[i].astimezone(ZONE).timetuple().tm_yday-1)/365.2425 for i in rows])
        f=np.column_stack([ret[rows,k], [np.abs(ret[i-19:i+1,k]).mean() for i in rows], [ret[i-4:i+1,k].sum() for i in rows], ret[rows-1,2], *[[float(times[i].astimezone(ZONE).weekday()==d) for i in rows] for d in range(4)], np.sin(yr),np.cos(yr),cv[rows]])
        # Prior phase reproduces the original next-session timing idea; target phase is a fair comparator for target-time fixed signs.
        base=np.column_stack([f,ph[j]])
        peaks,troughs=np.array([extremum(prices[:,k],q) for q in j]).T
        outcomes={'peak':peaks,'absolute_return':np.abs(ret[j,k]),'trough':troughs,'signed_return':ret[j,k],'absolute_index_excess':np.abs(ret[j,k]-ret[j,2])}
        out={'prior_phase_absolute_return':compare(f,ph[rows],outcomes['absolute_return'],train,hold,False),'targets':{}}
        for name,y in outcomes.items():
            binary=name in ('peak','trough'); branch={}
            for frame,mode in mods.items():
                fixed=(mode==1).astype(float)
                c=compare(base,fixed,y,train,hold,binary)
                c['descriptive_modalities']={label:{'n':int(mask.sum()),'mean':float(y[hold][mask].mean()) if mask.any() else None} for label,val in [('cardinal',0),('fixed',1),('mutable',2)] for mask in [mode[hold]==val]}
                c['midpoint_distance_mean_on_positive_peak_or_trough']=float(axis_distance(sky[j[hold][y[hold]==1],1 if frame=='tropical' else 2]).mean()) if binary and (y[hold]==1).any() else None
                branch[frame]=c
            out['targets'][name]=branch
        result[asset]=out
    return {'protocol':'fixed-axis-v1','skill_version':skill_version,'calendar_version':xc.__version__,'numpy_version':np.__version__,'data_class':m['data_class'],'evidence_status':'software-probe-only' if m['data_class']=='synthetic' else 'exploratory-only', 'manifest':m,'hashes':{'runner':sha(__file__),'market':sha(market),'ephemeris':sha(ephemeris),'manifest':sha(manifest),**({'controls':sha(controls)} if controls else {})},'controls':cn,'sample':{'sessions':len(p),'usable':len(rows),'training':split-RADIUS-1,'purge':RADIUS+1,'holdout':len(rows)-split,'holdout_start_feature':times[rows[split]].isoformat(),'holdout_end_target':times[j[-1]].isoformat()},'results':result,'primary_family':'2 stocks x 2 frames x (peak, absolute return); other outcomes and prior phase descriptive','limits':['Provider, adjustments, calendar and publication times require external review.','Centered extrema are labels only, not predictors; future positions are scheduled deterministic astronomy.','No causal, independent replication or trade conclusion; correlated markets and representations.','Block intervals exploratory, not confirmatory; no separate macro controls unless listed.']}


def demo(scenario):
    rng=np.random.default_rng(20261130); times=expected_times(); n=len(times); day=np.array([(t-times[0]).total_seconds()/86400 for t in times]); sun=(280+day*.986)%360; moon=(200+day*13.176)%360; sid=(moon-24.2)%360
    idx=rng.normal(0,.008,n); shock=rng.normal(0,1,(n,2)); sig=(modality(sid)==1).astype(float)[:,None]; amp=.009+(.020*sig if scenario=='positive' else 0); r=shock*amp+idx[:,None]*.4; prices=100*np.exp(np.cumsum(np.column_stack([r,idx]),axis=0))
    with tempfile.TemporaryDirectory() as folder:
        p,e,m=[Path(folder)/name for name in ('market.csv','sky.csv','manifest.json')]
        for path,header,values in [(p,['timestamp',*ASSETS,'IBOV'],prices),(e,['timestamp','sun_deg','moon_deg','moon_lahiri_deg'],np.column_stack([sun,moon,sid]))]:
            with path.open('w',newline='') as f:
                w=csv.writer(f); w.writerow(header); w.writerows([[t.isoformat(),*v] for t,v in zip(times,values)])
        m.write_text(json.dumps({'market_source':'generated '+scenario,'ephemeris_source':'synthetic linear clock, not actual sky','price_policy':'simulated prices','session_calendar':'BVMF dates plus scheduled close regimes','coverage_reviewed':True,'usage_rights':'synthetic','data_class':'synthetic','sidereal_convention':'Lahiri','coordinate_frame':FRAME}))
        return run(p,e,m)


def main():
    parser=argparse.ArgumentParser(); sub=parser.add_subparsers(dest='mode',required=True)
    d=sub.add_parser('demo'); d.add_argument('--scenario',choices=['null','positive'],required=True); d.add_argument('--output',required=True)
    s=sub.add_parser('study'); [s.add_argument('--'+arg,required=True) for arg in ('market','ephemeris','manifest','output')]; s.add_argument('--controls')
    a=parser.parse_args(); result=demo(a.scenario) if a.mode=='demo' else run(a.market,a.ephemeris,a.manifest,a.controls)
    Path(a.output).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__': main()
