"""Longitudinal household adaptation; aggregate-only output, no causal fit."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

CATS=('appliances','electronics','furniture','home_repairs','vehicles','vacations')
FIRST=2017*12+3
LAST=2024*12+11
EVAL=2020*12+3
LAG=28
MIN_N=30


def tag(m):return f'{m//12:04d}-{m%12+1:02d}'
def b(p):return 0 if p==0 else 1 if p<=.25 else 2 if p<=.5 else 3 if p<=.75 else 4
def mean(x):return sum(x)/len(x)
def avg(r,j):return mean([x[j] for x in r])
def rate(r,j):return avg(r,j)
def loss(r,p,j):return mean([(p(x)-x[j])**2 for x in r])
def hist(rows,m):return [x for x in rows if x[0]<=m-LAG]
def forecast(h,i,key,base):
    g=[x for x in h if key(x)==i]
    # Fixed shrinkage, no learned tuning. Historical category rate is fallback.
    return (sum(x[-1] for x in g)+50*base)/(len(g)+50)


def pairs_and_triples(rows):
    pairs=defaultdict(list);triples=defaultdict(list);counts={'eligible_pairs':0,'matched_pairs':0,'eligible_triples':0,'matched_triples':0}
    for (u,m),a in rows.items():
        if not FIRST<=m<=LAST-4:continue
        counts['eligible_pairs']+=1
        if m<=LAST-8:counts['eligible_triples']+=1
        nxt=rows.get((u,m+4));third=rows.get((u,m+8)) if m<=LAST-8 else None
        if nxt is None:continue
        counts['matched_pairs']+=1
        if third is not None:counts['matched_triples']+=1
        for i,k in enumerate(CATS):
            p=a[0][i];y=None if nxt[1] is None else nxt[1][i]
            if p is not None and y is not None:pairs[k].append((m,p,y))
            if third is None:continue
            q=nxt[0][i];z=None if third[1] is None else third[1][i]
            if any(x is None for x in (p,y,q,z)):continue
            triples[k].append((m,p,y,q,a[2],nxt[2],a[3],nxt[3],z))
    return pairs,triples,counts


def triple_summary(r):
    if len(r)<MIN_N:return {'suppressed':True}
    return {'n':len(r),'p':avg(r,1),'first_occurrence':avg(r,2),'q':avg(r,3),'second_occurrence':avg(r,8),'q_minus_p':mean([x[3]-x[1] for x in r]),'q_brier':loss(r,lambda x:x[3],8),'carry_brier':loss(r,lambda x:x[1],8)}


def partition(r,key,levels):
    groups={str(i):[x for x in r if key(x)==i] for i in levels}
    assert sum(map(len,groups.values()))==len(r)
    if any(0<len(g)<MIN_N for g in groups.values()):return {'suppressed_partition':True}
    return {k:triple_summary(g) for k,g in groups.items() if g}


def compare(rows):
    pairs,triples,counts=pairs_and_triples(rows);out={}
    for k in CATS:
        p,t=pairs[k],triples[k]
        pair_scores=[];triple_scores=[]
        for m in range(EVAL,LAST,4):
            g=[x for x in p if x[0]==m];h=hist(p,m)
            if not g or not h:continue
            base=avg(h,2);qs={i:forecast(h,i,lambda x:b(x[1]),base) for i in range(5)}
            pair_scores.append({'wave':tag(m),'n':len(g),'raw':loss(g,lambda x:x[1],2),'base':loss(g,lambda x:base,2),'calibrated':loss(g,lambda x:qs[b(x[1])],2)})
        # second horizon origin is m+4. Training triples' second origin also +4, so m gap is identical.
        for m in range(EVAL-4,LAST-4,4):
            g=[x for x in t if x[0]==m];h=hist(t,m)
            if not g or not h:continue
            base=avg(h,8)
            by_y={y:forecast(h,y,lambda x:x[2],base) for y in (0,1)}
            by_q={i:forecast(h,i,lambda x:b(x[3]),base) for i in range(5)}
            by_y_q={(y,i):forecast(h,(y,i),lambda x:(x[2],b(x[3])),by_y[y]) for y in (0,1) for i in range(5)}
            triple_scores.append({'wave':tag(m+4),'n':len(g),'raw_q':loss(g,lambda x:x[3],8),'carry_p':loss(g,lambda x:x[1],8),'base':loss(g,lambda x:base,8),'past_purchase':loss(g,lambda x:by_y[x[2]],8),'q_bin':loss(g,lambda x:by_q[b(x[3])],8),'joint':loss(g,lambda x:by_y_q[x[2],b(x[3])],8)})
        def pool(rr):
            if not rr:return None
            n=sum(x['n'] for x in rr)
            return {'n':n,'waves':len(rr),**{j:sum(x['n']*x[j] for x in rr)/n for j in rr[0] if j not in ('wave','n')}}
        # Group transitions only, not causal constraints; collapse missing into separate partition.
        def change(x,a,c):return 'missing' if x[a] is None or x[c] is None else 'same' if x[a]==x[c] else 'changed'
        out[k]={'pair_count':len(p),'triple_count':len(t),'pair_evaluation':pool(pair_scores),'triple_evaluation':pool(triple_scores),'overall_triples':triple_summary(t),'previous_purchase':partition(t,lambda x:x[2],(0,1)),
                'initial_probability_and_purchase':partition(t,lambda x:(0 if x[1]<=.25 else 1 if x[1]<=.75 else 2,x[2]),tuple((i,y) for i in range(3) for y in (0,1))),
                'budget_change':partition(t,lambda x:change(x,4,5),('same','changed','missing')),'income_change':partition(t,lambda x:change(x,6,7),('same','changed','missing'))}
    return {'coverage':counts,'categories':out,'lag_months':LAG,'shrinkage_count':50}


def self_test():
    # Two complete outcome types; known changes, no real observations.
    rows={}
    for u in range(60):
        y=int(u<30)
        for m,p,past in [(FIRST,.8,0),(FIRST+4,.2 if y else .8,y),(FIRST+8,.1,1-y)]:rows[u,m]=([p]*6,[past]*6,1,1)
    r=compare(rows);s=r['categories']['vehicles'];assert r['coverage']['matched_triples']==60
    assert abs(s['overall_triples']['q_minus_p']+.3)<1e-12 and abs(s['overall_triples']['q_brier']-.04)<1e-12
    assert s['previous_purchase']['1']['second_occurrence']==0
    del rows[0,FIRST+8];r=compare(rows);assert r['coverage']['matched_triples']==59
    assert r['categories']['vehicles']['previous_purchase']['suppressed_partition']
    assert len(hist([(EVAL-28,.1,1),(EVAL-24,.1,0)],EVAL))==1
    assert abs(forecast([(1,.2,1)],1,lambda x:1,.5)-26/51)<1e-12
    print('synthetic checks passed (not empirical evidence)')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--self-test',action='store_true');parser.add_argument('--workbook',type=Path);a=parser.parse_args()
    if a.self_test:self_test()
    else:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'subjective-judgment-action'))
        from linked_followup import load,study
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'judgment-action'))
        from probe import acquire,ATTRIBUTION
        raw,source=acquire() if a.workbook is None else (a.workbook.read_bytes(),{'attribution':ATTRIBUTION})
        rows,notice=load(raw);source['workbook_notice']=notice
        result=compare(rows);prior=study(rows)
        assert result['coverage']['matched_triples']==prior['with_third_wave']
        assert sum(c['pair_count'] for c in result['categories'].values())==78745
        assert all(result['categories'][k]['triple_count']==prior['categories'][k]['overall']['n'] for k in CATS)
        result['source']=source
        result['method']='Unweighted matched household reports; retrospective later-horizon prediction comparison, 28-month history lag proxy; not authenticated historical vintage, causal learning, or astrological test.'
        print('ADAPTATION_RESULT '+json.dumps(result,separators=(',',':'),sort_keys=True,allow_nan=False))
