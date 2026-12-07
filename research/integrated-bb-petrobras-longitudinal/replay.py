"""Retrospective operating-period and filing-clock comparison; no fitted model."""
import argparse
import csv
import json
from datetime import date, timedelta
from pathlib import Path
import hashlib
import numpy as np
import swisseph as swe

START, END = date(2019,1,1), date(2025,12,31)
IDS = {swe.get_planet_name(i):i for i in range(10)}
MAJOR = np.array([0,60,90,120,180])
SIGNS = 'Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
LORDS = 'Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter'.split()
CONTACTS = {'Jupiter':(5,7,9),'Saturn':(3,7,10),'Mars':(4,7,8)}
CASES = {
    'BBAS3': {'primary':'1853-08-31','alternatives':['1808-10-12','1893-01-31','1905-12-30'],
              'western':('Jupiter','Neptune',90),'vedic':('Saturn','Jupiter',7)},
    'PETR4': {'primary':'1954-04-02','alternatives':['1953-10-03','1954-03-12','1954-04-03'],
              'western':('Venus','Neptune',180),'vedic':('Saturn','Mars',3)}}
KEYS = ['pf_delinquency','debt_service_income','brent_month_mean','fx_usd_brl','bb_financial_revenue','bb_gross_intermediation','bb_provision_expense','bb_controlling_net','petr_revenue','petr_gross','petr_controlling_net']
PEER_KEYS = [t+'_'+k for t in ('ITUB4','PRIO3') for k in ('revenue','gross','attributable')]
FILE_KEYS = ['BBAS3_filing','PETR4_filing']


def qname(d):
    return f'{d.year}Q{(d.month-1)//3+1}'


def load_finance(repo, csv_dir=None):
    """Use retained source records; CSV option is for a verified local projection only."""
    if csv_dir:
        def read(n):
            with (csv_dir/(n+'.csv')).open(newline='',encoding='utf-8') as f:
                return {r['period']:{k:(v or None) if k in FILE_KEYS else (float(v) if v else None) for k,v in r.items() if k!='period'} for r in csv.DictReader(f)}
        return read('quarter'),read('annual')
    a=json.loads((repo/'research/material-transmission/aggregate-result.json').read_text(encoding='utf-8'))['analysis']
    b=json.loads((repo/'research/sector-conditioned/issuer-result.json').read_text(encoding='utf-8'))['analysis']
    q={p:{k:r.get(k) for k in KEYS} for p,r in a['quarterly'].items()}
    for p,r in q.items():
        y,n=int(p[:4]),int(p[-1]); end=f'{y}-{["03-31","06-30","09-30","12-31"][n-1]}'
        for t in ('ITUB4','PRIO3'):
            for k in ('revenue','gross','attributable'):
                r[t+'_'+k]=b['quarterly'].get(p,{}).get(t,{}).get(k)
        for t in CASES:
            r[t+'_filing']=next((x['earliest_received'] for x in b['filing_clock'] if x['ticker']==t and x['ref']==end),None)
        if p in b['quarterly']:
            for t,prefix,keys in [('BBAS3','bb_',('financial_revenue','gross_intermediation','controlling_net')),('PETR4','petr_',('revenue','gross','controlling_net'))]:
                for key,other in zip(keys,('revenue','gross','attributable')):
                    assert abs(r[prefix+key]-b['quarterly'][p][t][other])<1e-6
    annual={p:{k:r.get(k) for k in KEYS} for p,r in a['annual'].items()}
    return q,annual


def fingerprint(q,annual):
    # Round monetary/macro values to 6 decimal places; integer representation avoids float formatting differences.
    rows=[]
    for panel,keys in [(q,KEYS+PEER_KEYS+FILE_KEYS),(annual,KEYS)]:
        for p,r in sorted(panel.items()):
            rows.append([p]+[r.get(k) if k in FILE_KEYS or r.get(k) is None else int(round(r[k]*1e6)) for k in keys])
    data=json.dumps(rows,separators=(',',':')).encode()
    return hashlib.sha256(data).hexdigest()


def pos(j,body,flag):
    p,ret=swe.calc_ut(j,IDS[body],swe.FLG_MOSEPH|flag)
    if not ret&swe.FLG_MOSEPH or bool(ret&swe.FLG_SIDEREAL)!=bool(flag):
        raise ValueError('unexpected ephemeris flags')
    return p[0]


def jd(d,h): return swe.julday(d.year,d.month,d.day,h)

def dist(a,b): return np.abs((a-b+180)%360-180)

def runs(mask):
    x=np.asarray(mask,dtype=bool)
    return int(np.sum(x & ~np.r_[False,x[:-1]])) if len(x) else 0


def states(natal,transit):
    # Same angular family to each endpoint across every sampled natal time.
    e=np.abs(dist(transit[:,None],natal[None,:])[:,:,None]-MAJOR[None,None,:])
    return np.any(np.all(e<=3,axis=1),axis=1)


def natal_details(anchor,case,transits):
    j0=jd(date.fromisoformat(anchor),0)
    js=[j0+i/96 for i in range(121)]
    wa,wb,angle=case['western']; va,vb,count=case['vedic']
    a,b=[np.array([pos(j,body,0) for j in js]) for body in (wa,wb)]
    maxres=float(np.max(np.abs(dist(a,b)-angle)))
    wvalid=maxres<=5
    sa,sb=[sorted({int(pos(j,body,swe.FLG_SIDEREAL)//30) for j in js}) for body in (va,vb)]
    vvalid=len(sa)==len(sb)==1 and (sb[0]-sa[0])%12+1==count and count in CONTACTS.get(va,(7,))
    out={'anchor':anchor,'western_edge_valid':wvalid,'western_max_residual':round(maxres,6),
         'vedic_edge_valid':vvalid,'vedic_signs':[[SIGNS[s] for s in ss] for ss in (sa,sb)],'carriers':{}}
    masks={}
    for carrier in ('Jupiter','Saturn'):
        w=transits['western'][carrier]; v=(transits['vedic'][carrier]//30).astype(int)
        detail={}
        if wvalid:
            m1,m2=states(a,w),states(b,w); both=m1&m2
            masks['W_'+carrier]=both
            detail['western']={'first_days':int(sum(m1)), 'second_days':int(sum(m2)), 'joint_days':int(sum(both)), 'joint_runs':runs(both)}
        if vvalid:
            allowed=CONTACTS[carrier]
            m1=np.isin((sa[0]-v)%12+1,allowed);m2=np.isin((sb[0]-v)%12+1,allowed);both=m1&m2
            masks['V_'+carrier]=both
            possible=any((sa[0]-s)%12+1 in allowed and (sb[0]-s)%12+1 in allowed for s in range(12))
            assert possible or not any(both)
            detail['vedic']={'possible':possible,'first_days':int(sum(m1)), 'second_days':int(sum(m2)), 'joint_days':int(sum(both)), 'joint_runs':runs(both)}
        out['carriers'][carrier]=detail
    return out,masks


def run(q,annual):
    assert swe.version=='2.10.03';swe.set_sid_mode(swe.SIDM_LAHIRI)
    assert len(q)==28 and len(annual)==7
    assert sum(r['bb_controlling_net'] is not None for r in q.values())==16
    dates=[START+timedelta(days=i) for i in range((END-START).days+1)]
    filings=sorted({date.fromisoformat(r[k]) for r in q.values() for k in FILE_KEYS if r.get(k)})
    all_dates=dates+sorted(set(filings)-set(dates)); ix={d:i for i,d in enumerate(all_dates)}
    assert len(dates)==2557 and len(filings)>0
    t={frame:{b:np.array([pos(jd(d,12),b,flag) for d in all_dates]) for b in bodies} for frame,flag,bodies in [('western',0,('Jupiter','Saturn','Uranus')),('vedic',swe.FLG_SIDEREAL,('Jupiter','Saturn'))]}
    # Retain first-episode support separately from additional filing dates.
    main={f:{b:a[:len(dates)] for b,a in t[f].items()} for f in t}
    js=dist(main['western']['Jupiter'],main['western']['Saturn']);su=dist(main['western']['Saturn'],main['western']['Uranus'])
    j=(main['vedic']['Jupiter']//30).astype(int);s=(main['vedic']['Saturn']//30).astype(int)
    shared={'JS_conj':js<=3,'JS_square':abs(js-90)<=3,'SU_square':abs(su-90)<=3,'V_JS_direct':np.isin((s-j)%12+1,CONTACTS['Jupiter'])|np.isin((j-s)%12+1,CONTACTS['Saturn'])}
    all_results={}; primary_masks={}; all_masks={}
    for ticker,c in CASES.items():
        info={}
        for anchor in [c['primary']]+c['alternatives']:
            record,mask=natal_details(anchor,c,t)
            # The separate filing observations must not inflate contiguous daily exposure counts.
            for frame,carrier in [(f,b) for f in ('W','V') for b in ('Jupiter','Saturn')]:
                key=frame+'_'+carrier
                if key in mask:
                    daily=mask[key][:len(dates)]
                    rec=record['carriers'][carrier]['western' if frame=='W' else 'vedic']
                    rec['joint_days']=int(sum(daily));rec['joint_runs']=runs(daily)
            # Recompute marginal counts for the historical grid only.
            daily_record,daily_mask=natal_details(anchor,c,main)
            record=daily_record
            if anchor==c['primary']:
                primary_masks[ticker]=daily_mask;all_masks[ticker]=mask
            info[anchor]=record
        p=primary_masks[ticker]
        for a,record in info.items():
            if a==c['primary']: continue
            _,m=natal_details(a,c,main)
            record['primary_overlap']={k:{'both':int(sum(p[k]&m[k])), 'primary_only':int(sum(p[k]&~m[k])), 'alternative_only':int(sum(~p[k]&m[k]))} for k in p.keys()&m.keys()}
        all_results[ticker]=info
    period_rows=[]
    for period,r in sorted(q.items()):
        mask=np.array([qname(d)==period for d in dates]);n=int(sum(mask))
        exp={k:int(sum(v&mask)) for k,v in shared.items()}
        for ticker,mm in primary_masks.items():
            exp[ticker]={k:int(sum(v&mask)) for k,v in mm.items()}
        file_exp={}
        for ticker in CASES:
            f=r[ticker+'_filing']
            if f:
                i=ix[date.fromisoformat(f)]
                file_exp[ticker]={'date':f,'state':{k:bool(v[i]) for k,v in all_masks[ticker].items()}}
        prior=q.get(str(int(period[:4])-1)+period[4:]); delta={}
        for k in ['bb_gross_intermediation','bb_controlling_net','bb_provision_expense','petr_gross','petr_controlling_net','ITUB4_attributable','PRIO3_attributable']:
            delta[k]=round((r[k]-prior[k])/1000,3) if prior and r.get(k) is not None and prior.get(k) is not None else None
        period_rows.append({'period':period,'days':n,'exposure':exp,'filing_reference':file_exp,'yoy_change_brl_bn':delta,
                            'pf_delinquency':r['pf_delinquency'],'brent':round(r['brent_month_mean'],3)})
    assert sum(r['days'] for r in period_rows)==len(dates)
    for ticker,mm in primary_masks.items():
        for k,v in mm.items(): assert sum(x['exposure'][ticker][k] for x in period_rows)==int(sum(v))
    year_rows=[]
    for year,r in sorted(annual.items()):
        out={'year':year,'brent':round(r['brent_month_mean'],3),'pf_delinquency':r['pf_delinquency']}
        for k in KEYS[4:]:out[k]=None if r.get(k) is None else round(r[k]/1000,3)
        for prefix,gross,net,rev in [('bb','bb_gross_intermediation','bb_controlling_net','bb_financial_revenue'),('petr','petr_gross','petr_controlling_net','petr_revenue')]:
            out[prefix+'_gross_to_revenue_pct']=round(r[gross]/r[rev]*100,3)
            out[prefix+'_net_minus_gross_brl_bn']=round((r[net]-r[gross])/1000,3) if r.get(net) is not None else None
        year_rows.append(out)
    filing_summary={}
    for ticker,mm in primary_masks.items():
        rr=[x for x in period_rows if ticker in x['filing_reference']]
        filing_summary[ticker]={k:{'period_nonzero':sum(x['exposure'][ticker][k]>0 for x in rr), 'filing_active':sum(x['filing_reference'][ticker]['state'][k] for x in rr),'both':sum(x['exposure'][ticker][k]>0 and x['filing_reference'][ticker]['state'][k] for x in rr)} for k in mm}
    return {'provider':swe.version,'daily_dates':len(dates),'additional_filing_dates':len(all_dates)-len(dates), 'projection_sha256':fingerprint(q,annual), 'annual':year_rows,'anchors':all_results,'quarterly':period_rows,'filing_summary':filing_summary}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2]);p.add_argument('--csv-dir',type=Path)
    args=p.parse_args();q,a=load_finance(args.repo,args.csv_dir);print(json.dumps(run(q,a),indent=2,sort_keys=True))
