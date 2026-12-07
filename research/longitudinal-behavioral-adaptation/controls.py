"""Exploratory control: additional shrinkage versus outcome information in change groups."""
import json
from pathlib import Path
import sys
from analyze import CATS,EVAL,LAST,b,hist,avg,forecast,loss,pairs_and_triples
from circumstances import budget,income


def split_control(h,g,key,flag,prior):
    rates={};control={};unsplit={}
    for k,q in prior.items():
        cell=[x for x in h if key(x)==k];mean=avg(cell,8) if cell else q
        unsplit[k]=(len(cell)*mean+50*q)/(len(cell)+50)
        for f in (0,1):
            group=[x for x in cell if flag(x)==f];n=len(group)
            rates[k,f]=(sum(x[8] for x in group)+50*q)/(n+50)
            control[k,f]=(n*mean+50*q)/(n+50)
    return {'split':loss(g,lambda x:rates[key(x),flag(x)],8),'matched_shrinkage_no_group_outcomes':loss(g,lambda x:control[key(x),flag(x)],8),'unsplit_second_estimation':loss(g,lambda x:unsplit[key(x)],8)}


def run(rows):
    _,tr,coverage=pairs_and_triples(rows);out={}
    for k in CATS:
        t=tr[k];scores=[]
        for m in range(EVAL-4,LAST-4,4):
            g=[x for x in t if x[0]==m];h=hist(t,m)
            if not g or not h:continue
            base=avg(h,8);by_y={y:forecast(h,y,lambda x:x[2],base) for y in (0,1)}
            def key(x):return x[2],b(x[3])
            joint={(y,i):forecast(h,(y,i),key,by_y[y]) for y in (0,1) for i in range(5)}
            row={'n':len(g),'joint':loss(g,lambda x:joint[key(x)],8)}
            for label,flag in [('budget',budget),('income',income)]:
                row.update({label+'_'+a:v for a,v in split_control(h,g,key,flag,joint).items()})
            scores.append(row)
        n=sum(r['n'] for r in scores)
        out[k]={'n':n,'waves':len(scores),**{a:sum(r['n']*r[a] for r in scores)/n for a in scores[0] if a!='n'}}
        assert abs(out[k]['budget_unsplit_second_estimation']-out[k]['income_unsplit_second_estimation'])<1e-12
    return {'coverage':coverage,'categories':out,'method':'Same historical cells and n per subgroup, but substitute parent-cell outcome mean for subgroup mean. Control includes flag-dependent shrinkage but excludes its group-specific historical outcomes.'}


def self_test():
    # Equal subgroup outcome rates must make split and matched control identical.
    h=[(0,.4,0,.3,1,c,1,1,z) for c in (1,2) for z in (0,1)]
    key=lambda x:(0,2)
    r=split_control(h,h,key,budget,{(0,2):.3})
    assert abs(r['split']-r['matched_shrinkage_no_group_outcomes'])<1e-12
    print('matched-shrinkage control passed')


if __name__=='__main__':
    if '--self-test' in sys.argv:self_test()
    else:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'subjective-judgment-action'))
        from linked_followup import load
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'judgment-action'))
        from probe import acquire
        raw,source=acquire();rows,notice=load(raw);source['workbook_notice']=notice
        r=run(rows);r['source']=source
        print('CONTROL_RESULT '+json.dumps(r,separators=(',',':'),sort_keys=True,allow_nan=False))
