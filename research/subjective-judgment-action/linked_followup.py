"""Successive-horizon matched respondent analysis; no exact-target belief revisions.

Real run needs the previously qualified public SCE workbook. No record IDs are emitted.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import hashlib
import io
import json
import sys

CATEGORIES=('appliances','electronics','furniture','home_repairs','vehicles','vacations')
FIRST=2017*12+3
LAST=2024*12+11
EXPECTED_SHA='28a7db5ab148914c03e5a54883f583ce628ed1ee178f188f29c2c70a0f615ad2'
MIN_N=30


def summary(vals):
    n=len(vals)
    if n<MIN_N:return {'n':n,'suppressed':True}
    def mean(f):return sum(f(*v) for v in vals)/n
    return {'n':n,'first_probability':mean(lambda p,y,q,z:p),'first_occurrence':mean(lambda p,y,q,z:y),
            'second_probability':mean(lambda p,y,q,z:q),'second_occurrence':mean(lambda p,y,q,z:z),
            'successive_horizon_probability_change':mean(lambda p,y,q,z:q-p),
            'second_brier':mean(lambda p,y,q,z:(q-z)**2),
            'first_probability_as_second_forecast_brier':mean(lambda p,y,q,z:(p-z)**2)}


def bin3(p):return 'le25' if p<=.25 else 'gt25_le75' if p<=.75 else 'gt75'


def study(rows):
    """Rows keyed by opaque source ID and reference month; no external linkage."""
    groups=defaultdict(list);totals=defaultdict(list);missing=defaultdict(int);origins=pairs=triples=0
    for (u,m),a in rows.items():
        if not FIRST<=m<=LAST-8:continue
        origins+=1;b=rows.get((u,m+4));c=rows.get((u,m+8))
        if b is None:continue
        pairs+=1
        if c is None:continue
        triples+=1
        for i,k in enumerate(CATEGORIES):
            p=a[0][i];y=None if b[1] is None else b[1][i]
            q=b[0][i];z=None if c[1] is None else c[1][i]
            if any(x is None for x in (p,y,q,z)):
                missing[k]+=1;continue
            v=(p,y,q,z);totals[k].append(v)
            # Stratify by first probability and realized first purchase, not forecast error alone.
            groups[k,'first_probability_x_first_outcome',bin3(p)+'_'+str(y)].append(v)
            # Compare second forecast discrimination conditional on first purchase occurrence.
            groups[k,'second_probability_x_first_outcome',bin3(q)+'_'+str(y)].append(v)
            # Changes in planning or income variability are reported states, not interventions.
            for axis,j in [('budget',2),('income_variability',3)]:
                aa,bb=a[j],b[j]
                group='missing' if aa is None or bb is None else str(aa)+'_to_'+str(bb)
                groups[k,axis,group].append(v)
    if not triples:raise ValueError('No matched triples')
    results={}
    for k in CATEGORIES:
        axes={}
        for axis,levels in [('first_probability_x_first_outcome',[b+'_'+str(y) for b in ('le25','gt25_le75','gt75') for y in (0,1)]),('second_probability_x_first_outcome',[b+'_'+str(y) for b in ('le25','gt25_le75','gt75') for y in (0,1)]),('budget',[str(a)+'_to_'+str(b) for a in (1,2) for b in (1,2)]+['missing']),('income_variability',[str(a)+'_to_'+str(b) for a in (1,2,3) for b in (1,2,3)]+['missing'])]:
            counts=[len(groups[k,axis,l]) for l in levels];assert sum(counts)==len(totals[k])
            # Suppress metrics for the entire axis if one nonempty cell is small; avoid deriving it by subtraction.
            if any(0<n<MIN_N for n in counts):axes[axis]={'suppressed_partition':True}
            else:axes[axis]={l:summary(groups[k,axis,l]) for l in levels}
        assert len(totals[k])+missing[k]==triples
        results[k]={'overall':summary(totals[k]),'incomplete':missing[k],'groups':axes}
    return {'eligible_origins':origins,'with_second_wave':pairs,'with_third_wave':triples,'categories':results,
            'method':'unweighted matched triples; successive different four-month horizons, retrospective household reports; no causal or astro fit'}


def load(raw):
    # Reuse frozen source schema and parsing functions; do not modify the earlier research.
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'judgment-action'))
    from study import month,prob,binary,coded
    import openpyxl
    if hashlib.sha256(raw).hexdigest()!=EXPECTED_SHA:raise ValueError('Unqualified workbook vintage')
    wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    if wb.sheetnames!=['Data']:raise ValueError('Unexpected worksheets')
    ws=wb['Data'];notice=next(ws.values)[0]
    if not isinstance(notice,str) or 'Federal Reserve Bank of New York' not in notice:raise ValueError('Missing notice')
    names=next(ws.iter_rows(min_row=2,max_row=2,values_only=True));expected=['userid','date','k2e','qsp15new']+[f'qsp3_{i}' for i in range(1,10)]+[f'qsp4_{i}' for i in range(1,7)]
    if len(set(names))!=len(names) or not set(expected)<=set(names):raise ValueError('Schema mismatch')
    cols={k:names.index(k) for k in expected};rows={};n=0
    for r in ws.iter_rows(min_row=3,values_only=True):
        n+=1;u,d=r[cols['userid']],r[cols['date']]
        if u is None or d is None:raise ValueError('Missing panel key')
        if not isinstance(u,(str,int,float)) or isinstance(u,bool):raise ValueError('Invalid panel identifier')
        m=month(d)
        if not FIRST<=m<=LAST:continue
        if (u,m) in rows:raise ValueError('Duplicate panel key')
        past=[binary(r[cols[f'qsp3_{i}']]) for i in range(1,10)]
        y=None if any(x is None for x in past) or not any(past) or (past[7]==1 and sum(past)!=1) else past[:6]
        p=[prob(r[cols[f'qsp4_{i}']]) for i in range(1,7)]
        rows[u,m]=(p,y,coded(r[cols['k2e']],{1,2}),coded(r[cols['qsp15new']],{1,2,3}))
    if n!=33782 or len(rows)!=26053:raise ValueError('Source coverage mismatch')
    return rows,notice


def synthetic_check():
    # Deliberately artificial purchase sequences; only a software/control test.
    rows={}
    for u in range(60):
        y=int(u<30)
        rows[u,FIRST]=([.8]*6,[0]*6,1,1)
        rows[u,FIRST+4]=([.2 if y else .8]*6,[y]*6,1,2)
        rows[u,FIRST+8]=([.1]*6,[1-y]*6,1,2)
    r=study(rows);v=r['categories']['appliances'];g=v['groups']['first_probability_x_first_outcome']
    assert r['with_third_wave']==60 and v['overall']['n']==60
    assert abs(v['overall']['successive_horizon_probability_change']+.3)<1e-12
    assert abs(v['overall']['second_brier']-.04)<1e-12
    assert abs(g['gt75_1']['second_probability']-.2)<1e-12 and g['gt75_1']['second_occurrence']==0
    assert g['gt75_0']['second_occurrence']==1
    # Removing a row must not be silently treated as a zero outcome.
    del rows[0,FIRST+8];r=study(rows);v=r['categories']['appliances']
    assert r['with_third_wave']==59 and v['groups']['first_probability_x_first_outcome']['suppressed_partition']
    print('synthetic controls passed; no real panel executed')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workbook',type=Path);p.add_argument('--self-test',action='store_true');a=p.parse_args()
    if a.self_test:synthetic_check()
    elif a.workbook:
        rows,notice=load(a.workbook.read_bytes());r=study(rows);r['source']={'sha256':EXPECTED_SHA,'workbook_notice':notice};print(json.dumps(r,indent=2,sort_keys=True))
    else:p.error('Supply the qualified workbook or --self-test')
