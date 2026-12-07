"""Post-initial-result exploratory follow-up; documented change, not causal constraints."""
import json
from pathlib import Path
import sys
from analyze import CATS,EVAL,LAST,b,hist,avg,forecast,loss,pairs_and_triples,partition


def budget(x):
    return int(x[4] is not None and x[5] is not None and x[4]!=x[5])


def income(x):
    return int(x[6] is not None and x[7] is not None and x[6]!=x[7])


def run(rows):
    _,tr,counts=pairs_and_triples(rows);out={}
    for k in CATS:
        t=tr[k];group={a:partition(t,f,(0,1)) for a,f in [('budget',budget),('income',income)]};sc=[]
        for m in range(EVAL-4,LAST-4,4):
            g=[x for x in t if x[0]==m];h=hist(t,m)
            if not g or not h:continue
            base=avg(h,8);by_y={y:forecast(h,y,lambda x:x[2],base) for y in (0,1)}
            def jkey(x):return x[2],b(x[3])
            joint={(y,i):forecast(h,(y,i),jkey,by_y[y]) for y in (0,1) for i in range(5)}
            def add(f):
                keys=[(y,i,c) for y in (0,1) for i in range(5) for c in (0,1)]
                def key(x):return (*jkey(x),f(x))
                values={a:forecast(h,a,key,joint[a[:2]]) for a in keys}
                return loss(g,lambda x:values[key(x)],8)
            sc.append({'n':len(g),'joint':loss(g,lambda x:joint[jkey(x)],8),'plus_budget':add(budget),'plus_income':add(income)})
        n=sum(r['n'] for r in sc)
        out[k]={'n':len(t),'documented_change':group,'evaluation':{'n':n,'waves':len(sc),**{a:sum(r['n']*r[a] for r in sc)/n for a in ('joint','plus_budget','plus_income')}} if n else None}
    return {'coverage':counts,'categories':out,'definition':'documented change requires both nonmissing answers and different codes; all others include missing; not stable-state or causal effect'}


def self_test():
    assert budget((0,0,0,0,1,2,1,2,0))==1
    assert income((0,0,0,0,1,2,1,2,0))==1
    assert budget((0,0,0,0,None,2,1,1,0))==0
    assert income((0,0,0,0,1,1,2,None,0))==0
    print('documented-change controls passed')


if __name__=='__main__':
    if '--self-test' in sys.argv:self_test()
    else:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'subjective-judgment-action'))
        from linked_followup import load
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'judgment-action'))
        from probe import acquire
        raw,source=acquire();rows,notice=load(raw);source['workbook_notice']=notice
        result=run(rows);result['source']=source
        print('CIRCUMSTANCES_RESULT '+json.dumps(result,separators=(',',':'),sort_keys=True,allow_nan=False))
