"""Outcome-blind corporate geometry, with the atlas's date envelope and orbs."""
import itertools as it
import json
from datetime import datetime, timedelta
import numpy as np
import swisseph as swe

B=('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto')
C=(swe.SUN,swe.MOON,swe.MERCURY,swe.VENUS,swe.MARS,swe.JUPITER,swe.SATURN,swe.URANUS,swe.NEPTUNE,swe.PLUTO)
S=('Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces')
L=(4,3,2,1,0,2,3,4,5,6,6,5)
D={0:(7,),1:(7,),2:(7,),3:(7,),4:(4,7,8),5:(5,7,9),6:(3,7,10)}
A={'conjunction':0,'sextile':60,'square':90,'trine':120,'opposition':180}
PRIMARY={'BBAS3':'1853-08-31','ITUB4':'1943-09-09','PETR4':'1954-04-02','PRIO3':'2008-10-13','VALE3':'1943-01-11','CMIN3':'2007-04-12','SLCE3':'1977-06-03','AGRO3':'2005-09-23','WEGE3':'1961-06-30','TOTS3':'1983-12-13'}
ALTERNATE={'BBAS3':['1808-10-12','1853-07-05','1905-12-30'],'ITUB4':['2008-11-03','2009-02-18'],'PETR4':['1953-10-03','1954-03-12','1954-04-03'],'VALE3':['1942-06-01'],'WEGE3':['1961-09-16']}

def pos(t,ids,sid=False):
    jd=swe.julday(t.year,t.month,t.day,t.hour+t.minute/60,swe.GREG_CAL)
    out=[]
    for i in ids:
        p,f=swe.calc_ut(jd,C[i],swe.FLG_MOSEPH|(swe.FLG_SIDEREAL if sid else 0))
        assert f&swe.FLG_MOSEPH and bool(f&swe.FLG_SIDEREAL)==sid and 0<=p[0]<360
        out.append(p[0])
    return out

def ang(a,b):return np.abs((a-b+180)%360-180)
def signs(a):return np.floor(a/30).astype(int)
def sample(d):
    t=datetime.fromisoformat(d)
    ts=[t+timedelta(minutes=15*i) for i in range(121)]
    return np.array([pos(x,range(10)) for x in ts]),np.array([pos(x,range(7),True) for x in ts])
def path(r,i):
    p=[i]
    while True:
        j=L[r[p[-1]]];p.append(j)
        if j in p[:-1]:return '>'.join(B[k] for k in p)

def profile(w,v):
    ss=signs(v);es=[];vs=[]
    for a,b in it.combinations([0,2,3,4,5,6,7,8,9],2):
        for k,x in A.items():
            err=np.abs(ang(w[:,a],w[:,b])-x)
            if np.max(err)<=5:es.append([B[a],B[b],k,round(float(np.max(err)),6)])
    for a,b in it.permutations(range(7),2):
        n=(ss[:,b]-ss[:,a])%12+1
        if np.isin(n,D[a]).all():vs.append([B[a],B[b],sorted(set(map(int,n)))])
    return {'w_signs':{b:'/'.join(S[j] for j in sorted(set(signs(w[:,i])))) for i,b in enumerate(B)},'v_signs':{b:'/'.join(S[j] for j in sorted(set(ss[:,i]))) for i,b in enumerate(B[:7])},'w_edges':es,'v_edges':vs,'v_paths':{B[i]:sorted({path(r,i) for r in ss}) for i in range(7)}}

# Exploratory focal relationships selected from stable natal profiles, not optimized on returns.
FOCUS={
 'BBAS3':(('Jupiter','Neptune','square'),('Saturn','Jupiter')),
 'ITUB4':(('Mercury','Uranus','trine'),('Saturn','Venus')),
 'PETR4':(('Venus','Neptune','opposition'),('Saturn','Mars')),
 'PRIO3':(('Jupiter','Saturn','trine'),('Jupiter','Saturn')),
 'VALE3':(('Saturn','Pluto','sextile'),('Mars','Saturn')),
 'CMIN3':(('Jupiter','Saturn','trine'),('Jupiter','Saturn')),
 'SLCE3':(('Jupiter','Neptune','opposition'),('Saturn','Mars')),
 'AGRO3':(('Jupiter','Pluto','sextile'),('Saturn','Mars')),
 'WEGE3':(('Jupiter','Neptune','square'),None),
 'TOTS3':(('Mercury','Saturn','sextile'),('Saturn','Mercury')),
}

def wc(trans,natal):
    dist=ang(trans[:,None],natal[None,:])
    return np.logical_or.reduce([np.max(np.abs(dist-a),axis=1)<=3 for a in A.values()])
def vc(trans,natal,graha):
    return np.isin((signs(natal)[None,:]-signs(trans)[:,None])%12+1,D[graha]).all(axis=1)
def runs(m,days):
    starts=np.where(m & ~np.r_[False,m[:-1]])[0];ends=np.where(m & ~np.r_[m[1:],False])[0]
    assert len(starts)==len(ends)
    out=[[days[i],days[j]] for i,j in zip(starts,ends)]
    assert sum(j-i+1 for i,j in zip(starts,ends))==int(m.sum())
    return out

def study():
    assert swe.version=='2.10.03';swe.set_sid_mode(swe.SIDM_LAHIRI)
    t0=datetime(2026,1,1,12);times=[t0+timedelta(days=i) for i in range(730)]
    days=[t.strftime('%Y-%m-%d') for t in times];assert days[-1]=='2027-12-31'
    ix=days.index('2026-12-07');q3=np.array([d[:4]=='2026' and '07'<=d[5:7]<='09' for d in days]);ytd=np.array([d<='2026-12-07' for d in days]);future=np.array([d[:4]=='2027' for d in days])
    tw=np.array([pos(t,range(10)) for t in times]);tv=np.array([pos(t,range(7),True) for t in times])
    def summaries(m):
        return {'q3_2026':int(m[q3].sum()),'through_asof_2026':int(m[ytd].sum()),'asof':bool(m[ix]),'2027_days':int(m[future].sum()),'2027_runs':runs(m[future],np.array(days)[future])}
    out={'provider':swe.version,'dates':{'as_of':'2026-12-07T12:00:00Z','calendar_days':730,'q3':92,'through_asof':ix+1,'2027':365},'sky':{'tropical':{b:[round(float(tw[ix,i]),6),S[signs(tw[ix,i])]] for i,b in enumerate(B)},'lahiri':{b:[round(float(tv[ix,i]),6),S[signs(tv[ix,i])]] for i,b in enumerate(B[:7])}},'shared':{},'companies':{},'pairs':{}}
    for a,b,x in [('Saturn','Neptune',0),('Jupiter','Saturn',120),('Uranus','Pluto',120),('Uranus','Neptune',60)]:
        m=np.abs(ang(tw[:,B.index(a)],tw[:,B.index(b)])-x)<=3
        out['shared'][f'W {a}-{b} {x}']=summaries(m)
    for a,b in [(5,6),(6,5)]:
        m=np.isin((signs(tv[:,b])-signs(tv[:,a]))%12+1,D[a]);out['shared'][f'V {B[a]}>{B[b]}']=summaries(m)
    masks={}
    for k,d in PRIMARY.items():
        w,v=sample(d);p=profile(w,v);f,g=FOCUS[k]
        assert f in [tuple(e[:3]) for e in p['w_edges']]
        assert g is None or g in [tuple(e[:2]) for e in p['v_edges']]
        row={'date':d,'profile':p,'western_focus':list(f),'vedic_focus':list(g) if g else None,'alternatives':{},'transits':{},'asof_single_contacts':{}}
        for alt in ALTERNATE.get(k,[]):
            aw,av=sample(alt);ap=profile(aw,av)
            row['alternatives'][alt]={'W_focus_stable':f in [tuple(e[:3]) for e in ap['w_edges']],'V_focus_stable':g in [tuple(e[:2]) for e in ap['v_edges']] if g else None}
        for a in (5,6):
            i,j=map(B.index,f[:2]);m=wc(tw[:,a],w[:,i])&wc(tw[:,a],w[:,j]);key='W_'+B[a];row['transits'][key]=summaries(m);masks[k,key]=m
            row['asof_single_contacts'][key]={B[z]:[name for name,angle in A.items() if np.max(np.abs(ang(tw[ix,a],w[:,z])-angle))<=3] for z in (i,j)}
            if g:
                i,j=map(B.index,g);m=vc(tv[:,a],v[:,i],a)&vc(tv[:,a],v[:,j],a);key='V_'+B[a];row['transits'][key]=summaries(m);masks[k,key]=m
                row['asof_single_contacts'][key]={B[z]:sorted(set(map(int,(signs(v[:,z])-signs(tv[ix,a]))%12+1))) if vc(tv[:,a],v[:,z],a)[ix] else [] for z in (i,j)}
                row['transits'][key]['possible_transit_signs']=[S[z] for z in range(12) if np.isin((signs(v[:,i])-z)%12+1,D[a]).all() and np.isin((signs(v[:,j])-z)%12+1,D[a]).all()]
            else:row['transits']['V_'+B[a]]=None
        # Exploratory role composition added after seeing sparse joint contacts.
        # Do not pool these categories with the original joint-edge screen.
        row['role_modes']={}
        for label,edge in (('W',f[:2]),('V',g)):
            if edge is None:row['role_modes'][label]=None;continue
            i,j=map(B.index,edge)
            def cm(a,z):return wc(tw[:,a],w[:,z]) if label=='W' else vc(tv[:,a],v[:,z],a)
            x1,x2,y1,y2=cm(5,i),cm(5,j),cm(6,i),cm(6,j)
            e1=x1|y1;e2=x2|y2;joint=(x1&x2)|(y1&y2)
            mm={'neither':~e1&~e2,'first_only':e1&~e2,'second_only':~e1&e2,'distributed_both':e1&e2&~joint,'same_body_joint':joint}
            assert np.stack(list(mm.values())).sum(axis=0).min()==1 and np.stack(list(mm.values())).sum(axis=0).max()==1
            row['role_modes'][label]={'asof':next(n for n,m in mm.items() if m[ix]),'2027_days':{n:int(m[future].sum()) for n,m in mm.items()},'dual_same_endpoint_2027':[int((x1&y1)[future].sum()),int((x2&y2)[future].sum())],'dual_same_endpoint_asof':[bool((x1&y1)[ix]),bool((x2&y2)[ix])]}
        out['companies'][k]=row
    for a,b in [('BBAS3','ITUB4'),('PETR4','PRIO3'),('VALE3','CMIN3'),('SLCE3','AGRO3'),('WEGE3','TOTS3'),('BBAS3','SLCE3'),('BBAS3','WEGE3'),('SLCE3','WEGE3')]:
        pairs={}
        for kind in ('W_Jupiter','W_Saturn','V_Jupiter','V_Saturn'):
            if (a,kind) not in masks or (b,kind) not in masks:pairs[kind]=None;continue
            x=masks[a,kind][future];z=masks[b,kind][future];dd=np.array(days)[future]
            aonly=x&~z;bonly=z&~x
            counts=[int((x&z).sum()),int(aonly.sum()),int(bonly.sum()),int((~x&~z).sum())];assert sum(counts)==365
            pairs[kind]={'both_a_b_neither':counts,'exclusive_runs_a_b':[len(runs(aonly,dd)),len(runs(bonly,dd))],'gate_20_days_and_10_runs_each':bool(min(counts[1:3])>=20 and min(len(runs(aonly,dd)),len(runs(bonly,dd)))>=10)}
        out['pairs'][a+'__'+b]=pairs
    return out

if __name__=='__main__':
    print(json.dumps(study(),sort_keys=True,separators=(',',':')))
