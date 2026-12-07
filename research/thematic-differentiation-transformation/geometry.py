"""Long-window contact geometry using the exact earlier focal conventions."""
import importlib.util
import itertools as it
import json
from datetime import datetime,timedelta
from pathlib import Path
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'astrological-thematic-intelligence'/'geometry.py'
spec=importlib.util.spec_from_file_location('prior_geometry',OLD)
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
PAIRS=[('BBAS3','ITUB4'),('PETR4','PRIO3'),('VALE3','CMIN3'),('SLCE3','AGRO3'),('WEGE3','TOTS3'),('BBAS3','SLCE3'),('BBAS3','WEGE3'),('SLCE3','WEGE3'),('PETR4','TOTS3'),('BBAS3','VALE3'),('PRIO3','CMIN3')]
EVENTS={'2017-04-04':'PETR4','2021-07-05':'PETR4','2025-11-27':'PETR4','2026-11-23':'PETR4','2026-07-03':'BBAS3','2026-07-07':'BBAS3','2026-07-15':'BBAS3','2026-08-26':'BBAS3','2026-11-12':'BBAS3'}
MODES=('neither','first_only','second_only','distributed_both','same_body_joint')
def classify(c):
    x1,x2,y1,y2=c
    a=x1|y1;b=x2|y2;j=(x1&x2)|(y1&y2)
    m=np.stack([~a&~b,a&~b,~a&b,a&b&~j,j])
    assert (m.sum(axis=0)==1).all()
    return m.argmax(axis=0)
def contacts(w,v,f,k,tw,tv):
    i,j=map(g.B.index,f[:2])
    return np.array([g.wc(tw[:,a],w[:,z]) if k=='W' else g.vc(tv[:,a],v[:,z],a) for a in (5,6) for z in (i,j)])
def measures(c):
    x1,x2,y1,y2=c
    return {'J_joint':x1&x2,'S_joint':y1&y2,'distributed':classify(c)==3,'dual_endpoint':(x1&y1)|(x2&y2)}
def tally(m):
    z=np.where(m)[0]
    if not len(z):return [0,0,0]
    return [int(len(z)),int(1+(np.diff(z)>1).sum()),int(1+(np.diff(z)>31).sum())]
def pair(x,y):
    a,b=x&~y,y&~x
    aa,bb=tally(a),tally(b)
    out=[int((x&y).sum()),aa,bb,int((~x&~y).sum())]
    assert out[0]+aa[0]+bb[0]+out[3]==len(x)
    return {'both_a_b_neither':out,'gate_runs':min(aa[0],bb[0])>=20 and min(aa[1],bb[1])>=10,'gate_gap30':min(aa[0],bb[0])>=20 and min(aa[2],bb[2])>=10}
def main():
    assert g.swe.version=='2.10.03';g.swe.set_sid_mode(g.swe.SIDM_LAHIRI)
    a=datetime(2009,1,1,12);b=datetime(2027,12,31,12)
    ts=[a+timedelta(days=i) for i in range((b-a).days+1)]
    days=np.array([t.strftime('%Y-%m-%d') for t in ts])
    tw=np.array([g.pos(t,range(10)) for t in ts]);tv=np.array([g.pos(t,range(7),True) for t in ts])
    windows={'all':np.ones(len(days),bool),'2009-18':days<'2019','2019-25':(days>='2019')&(days<'2026'),'2026':(days>='2026')&(days<'2027'),'2027':days>='2027'}
    assert sum(int(m.sum()) for n,m in windows.items() if n!='all')==len(days)
    windows['2009-25']=days<'2026'
    windows['through_asof']=days<='2026-12-07'
    out={'provider':g.swe.version,'windows':{n:int(m.sum()) for n,m in windows.items()},'companies':{},'comparisons':{},'vedic_equivalence':[],'quarters':{},'events':{}}
    cs={};sign_vectors={};natal={}
    old=json.loads((OLD.parent/'geometry-witness.json').read_text())
    for ticker,d in g.PRIMARY.items():
        w,v=g.sample(d);natal[ticker]=(w,v)
        f,h=g.FOCUS[ticker];p=g.profile(w,v)
        assert f in [tuple(e[:3]) for e in p['w_edges']]
        assert h is None or h in [tuple(e[:2]) for e in p['v_edges']]
        out['companies'][ticker]={}
        for k,edge in [('W',f),('V',h)]:
            if edge is None:continue
            c=contacts(w,v,edge,k,tw,tv);cs[ticker,k]=c
            m=measures(c);mode=classify(c)
            out['companies'][ticker][k]={n:{'measures':{key:tally(z[win]) for key,z in m.items()},'mode_days':np.bincount(mode[win],minlength=5).tolist()} for n,win in windows.items()}
            for j,planet in [('J_joint','Jupiter'),('S_joint','Saturn')]:
                assert int(m[j][windows['2027']].sum())==old['companies'][ticker]['transits'][k+'_'+planet][3],(ticker,k,j)
            assert out['companies'][ticker][k]['2027']['mode_days']==[old['companies'][ticker]['role_modes'][k]['2027_days'][x] for x in MODES]
            if k=='V':
                sig=np.array(list(it.product(range(12),repeat=2)))
                i,j=map(g.B.index,edge[:2])
                sign_vectors[ticker]=np.array([np.isin((g.signs(v[:,z])[None,:]-sig[:,idx,None])%12+1,g.D[a]).all(axis=1) for idx,a in enumerate((5,6)) for z in (i,j)])
    for x,y in it.combinations(sign_vectors,2):
        a,b=sign_vectors[x],sign_vectors[y]
        same=bool(np.array_equal(a,b));rev=bool(np.array_equal(a,b[[1,0,3,2]]))
        if same or rev:
            ca,cb=cs[x,'V'],cs[y,'V']
            assert (same and np.array_equal(ca,cb)) or (rev and np.array_equal(ca,cb[[1,0,3,2]]))
            out['vedic_equivalence'].append({'a':x,'b':y,'same':same,'reversed':rev})
    for x,y in PAIRS:
        out['comparisons'][x+'__'+y]={}
        for k in ('W','V'):
            if (x,k) not in cs or (y,k) not in cs:continue
            a,b=measures(cs[x,k]),measures(cs[y,k])
            out['comparisons'][x+'__'+y][k]={n:{z:pair(a[z][win],b[z][win]) for z in a} for n,win in windows.items()}
    shw=np.abs(g.ang(tw[:,5],tw[:,6])-120)<=3
    shv=np.isin((g.signs(tv[:,6])-g.signs(tv[:,5]))%12+1,g.D[5])
    for y in range(2023,2026):
        for q in range(1,5):
            win=np.array([d.startswith(str(y)) and (int(d[5:7])-1)//3+1==q for d in days])
            out['quarters'][f'{y}Q{q}']={'days':int(win.sum()),'shared':[int(shw[win].sum()),int(shv[win].sum())],'companies':{t:{k:np.bincount(classify(cs[t,k])[win],minlength=5).tolist() for k in ('W','V') if (t,k) in cs} for t in ('BBAS3','ITUB4','PETR4','PRIO3')}}
    for date,ticker in EVENTS.items():
        t=datetime.fromisoformat(date)+timedelta(hours=3)
        tt=[t+timedelta(hours=3*i) for i in range(8)]
        ew=np.array([g.pos(z,range(10)) for z in tt]);ev=np.array([g.pos(z,range(7),True) for z in tt])
        w,v=natal[ticker];f,h=g.FOCUS[ticker]
        row={'ticker':ticker,'samples':8}
        for k,edge in [('W',f),('V',h)]:
            c=contacts(w,v,edge,k,ew,ev)
            row[k]={'contacts':c.sum(axis=1).tolist(),'modes':np.bincount(classify(c),minlength=5).tolist()}
        row['shared']=[int((np.abs(g.ang(ew[:,5],ew[:,6])-120)<=3).sum()),int(np.isin((g.signs(ev[:,6])-g.signs(ev[:,5]))%12+1,g.D[5]).sum())]
        out['events'][date]=row
    return out
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,separators=(',',':')))
