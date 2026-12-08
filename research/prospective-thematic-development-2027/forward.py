"""Reproduce the prospective focal-contact runs, not financial predictions."""
from datetime import datetime, timedelta
import json
import numpy as np
import swisseph as swe
swe.set_sid_mode(swe.SIDM_LAHIRI)
assert swe.version=='2.10.03'
B=(swe.SUN,swe.MOON,swe.MERCURY,swe.VENUS,swe.MARS,swe.JUPITER,swe.SATURN,swe.URANUS,swe.NEPTUNE,swe.PLUTO)
FOCUS={'BBAS3':('1853-08-31',(5,8,90),(6,5,7)), 'PETR4':('1954-04-02',(3,8,180),(6,4,3))}
A=(0,60,90,120,180); D={5:(5,7,9),6:(3,7,10)}
def pos(t,ids,sid=False):
    jd=swe.julday(t.year,t.month,t.day,t.hour+t.minute/60,swe.GREG_CAL)
    out=[]
    for i in ids:
        p,f=swe.calc_ut(jd,B[i],swe.FLG_MOSEPH|(swe.FLG_SIDEREAL if sid else 0))
        assert f&swe.FLG_MOSEPH and bool(f&swe.FLG_SIDEREAL)==sid and 0<=p[0]<360
        out.append(p[0])
    return out
def ang(a,b):return np.abs((a-b+180)%360-180)
def signs(a):return np.floor(a/30).astype(int)
start=datetime(2026,12,8); end=datetime(2027,12,31);days=(end-start).days+1
# Same 8-point BRT date reference sampling as PR53 (03 UTC to next 00 UTC).
ts=[start+timedelta(days=i,hours=3+3*j) for i in range(days) for j in range(8)]
tw=np.array([pos(x,(5,6)) for x in ts]);tv=np.array([pos(x,(5,6),True) for x in ts])
labels=['neither','first_only','second_only','distributed','joint']; result={}
for ticker,(date,wf,vf) in FOCUS.items():
    ds=datetime.fromisoformat(date);ns=[ds+timedelta(minutes=15*i) for i in range(121)]
    w=np.array([pos(x,wf[:2]) for x in ns]);v=np.array([pos(x,vf[:2],True) for x in ns]);assert np.max(np.abs(ang(w[:,0],w[:,1])-wf[2]))<=5;assert ((signs(v[:,1])-signs(v[:,0]))%12+1==vf[2]).all()
    result[ticker]={}
    for k,trans,natal in [('W',tw,w),('V',tv,v)]:
        cs=[]
        for a in range(2):
            for z in range(2):
                if k=='W':
                    dis=ang(trans[:,a,None],natal[None,:,z]);m=np.logical_or.reduce([np.max(np.abs(dis-x),axis=1)<=3 for x in A])
                else:m=np.isin((signs(natal[None,:,z])-signs(trans[:,a,None]))%12+1,D[a+5]).all(axis=1)
                cs.append(m)
        x1,x2,y1,y2=cs;e1=x1|y1;e2=x2|y2;j=(x1&x2)|(y1&y2);m=np.stack([~e1&~e2,e1&~e2,~e1&e2,e1&e2&~j,j]);assert (m.sum(axis=0)==1).all()
        # Retain actual 4-contact state on all 8 sampled points, with mixed days explicit.
        states=np.array(cs,dtype=int).T.reshape(days,8,4);out=[]
        for i,day in enumerate(states):
            key=''.join(str(x) for x in day[0]) if (day==day[0]).all() else 'mixed:'+','.join(sorted(set(''.join(str(x) for x in row) for row in day)))
            if not out or out[-1]['state']!=key:out.append({'start':(start+timedelta(days=i)).date().isoformat(),'end':(start+timedelta(days=i)).date().isoformat(),'state':key})
            else:out[-1]['end']=(start+timedelta(days=i)).date().isoformat()
        result[ticker][k]=out
print(json.dumps({'provider':swe.version,'frame':'Moshier tropical / Lahiri sidereal','start':str(start.date()),'end':str(end.date()),'bit_order':['Jupiter/Guru first','Jupiter/Guru second','Saturn/Shani first','Saturn/Shani second'],'daily_reference_samples':8,'issuer_runs':result},indent=2))
