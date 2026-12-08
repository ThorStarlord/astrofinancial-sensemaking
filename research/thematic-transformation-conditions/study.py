"""Exploratory source-derived financial comparisons and date-window symbolic geometry."""
import json
from datetime import datetime,timedelta
import numpy as np
import swisseph as s

# BRL million. Table 29, Q3 2026 BB managerial report, 9M25 and 9M26.
FEE={'fund_admin':[7816,8705],'insurance_pension_capitalization':[4541,4536],'accounts':[4077,4148],'consortia':[2597,2926],'cards':[1513,1547],'credit_guarantees':[1008,1130],'collections':[879,837],'payment_collection':[723,741],'capital_markets':[543,394],'treasury_official_funds':[222,222],'other':[2059,2036]}
FEE_TOTAL=[25978,27222]
# Table 71, third-party funds under management, not bank assets or net subscriptions.
AUM={'institutional':[651554,717984,740600],'public':[532560,572761,505577],'corporate':[164544,161346,168824],'high_income':[129426,152664,163433],'retail':[99286,110686,142409],'RPPS':[96402,108096,110492],'other':[94763,111288,140243]}
AUM_TOTAL=[1768534,1934825,1971579]
# 41.9bn combined Pronampe/PEAC-FGI outstanding, rounded; reported growth rates.
MPME=[118540,110476,108856]
GUARANTEED=41900
# Document-derived values; separate transaction terms from realized investment.
NEOMILLE={'total_brl_m':2800,'primary_brl_m':1800,'max_contingent_brl_m':397,'stake_pct':42,'mills_kt_per_year':[[1100,1700],[675,1500]],'ethanol_capacity_ml_per_year':[800,1500]}
DATES=[('PETR4','2025-12-16','solar agreement'),('PETR4','2026-01-22','solar competition approval'),('PETR4','2026-04-23','Braskem agreement'),('PETR4','2026-05-20','solar closing'),('PETR4','2026-06-03','Braskem joint control effective'),('PETR4','2026-06-19','biorefinery FID'),('PETR4','2026-11-11','Logum agreement signing'),('PETR4','2026-11-12','Logum disclosure'),('PETR4','2026-11-23','Neomille, business plan and extraordinary dividend decisions'),('BBAS3','2026-08-24','App BB launch'),('BBAS3','2026-08-26','rural renegotiation launch comparator'),('BBAS3','2026-11-11','results and capital allocation guidance')]
ANCHORS={'PETR4':['1954-04-02','1954-04-03','1953-10-03'],'BBAS3':['1853-08-31','1853-07-05','1808-10-12']}
FOCUS={'PETR4':((3,8,180),(6,4,3)),'BBAS3':((5,8,90),(6,5,7))}
NAMES=('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto')
B=(s.SUN,s.MOON,s.MERCURY,s.VENUS,s.MARS,s.JUPITER,s.SATURN,s.URANUS,s.NEPTUNE,s.PLUTO)
SIGNS=('Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces')
L=(4,3,2,1,0,2,3,4,5,6,6,5)
A=(0,60,90,120,180);D={2:(7,),3:(7,),4:(4,7,8),5:(5,7,9),6:(3,7,10)}
def positions(t,sid=False):
    j=s.julday(t.year,t.month,t.day,t.hour+t.minute/60,s.GREG_CAL);r=[]
    for b in B[:7] if sid else B:
        p,f=s.calc_ut(j,b,s.FLG_MOSEPH|(s.FLG_SIDEREAL if sid else 0))
        assert f&s.FLG_MOSEPH and bool(f&s.FLG_SIDEREAL)==sid and 0<=p[0]<360
        r.append(p[0])
    return r
def ang(a,b):return np.abs((a-b+180)%360-180)
def signs(a):return np.floor(a/30).astype(int)
def profile(n,sid):
    si=signs(n);out={'signs':{NAMES[i]:[SIGNS[j] for j in sorted(set(si[:,i]))] for i in range(n.shape[1])},'edges':[],'paths':{}}
    if sid:
        for i in range(2,7):
            for k in range(7):
                if i!=k and np.isin((si[:,k]-si[:,i])%12+1,D[i]).all():out['edges'].append([NAMES[i],NAMES[k],sorted(set(map(int,(si[:,k]-si[:,i])%12+1)))])
    else:
        for i in (0,2,3,4,5,6,7,8,9):
            for k in range(i+1,10):
                if k==1:continue
                for a in A:
                    if np.max(np.abs(ang(n[:,i],n[:,k])-a))<=5:out['edges'].append([NAMES[i],NAMES[k],a])
    for i in range(2,n.shape[1]):
        paths=set()
        for r in si:
            p=[i]
            while True:
                k=L[r[p[-1]]];p.append(k)
                if k in p[:-1]:break
            paths.add('>'.join(NAMES[k] for k in p))
        out['paths'][NAMES[i]]=sorted(paths)
    return out

def contacts(n,t,sid):
    # Fixed exploratory role set: Mercury, Venus, Mars, Jupiter, Saturn carriers,
    # to the focal endpoints plus Mercury/Venus/Mars/Saturn; retain all results,
    # no post-hoc selection or empirical interpretation.
    def one(a,z):
        if sid:
            return np.isin((signs(n[None,:,z])-signs(t[:,a,None]))%12+1,D[a]).all(axis=1)
        d=ang(t[:,a,None],n[None,:,z]);return np.logical_or.reduce([np.max(np.abs(d-x),axis=1)<=3 for x in A])
    return one

def main():
    assert s.version=='2.10.03';s.set_sid_mode(s.SIDM_LAHIRI)
    fees={k:b-a for k,(a,b) in FEE.items()};fd=FEE_TOTAL[1]-FEE_TOTAL[0]
    assert abs(sum(fees.values())-fd)<=3
    assert all(abs(sum(v[i] for v in AUM.values())-AUM_TOTAL[i])<=2 for i in range(3))
    aum_q={k:v[2]-v[1] for k,v in AUM.items()};aum_y={k:v[2]-v[0] for k,v in AUM.items()}
    # Back-calculation from rounded level and growth is only approximate and scope-sensitive.
    g=[GUARANTEED/1.282,GUARANTEED/1.047,GUARANTEED]
    secondary=NEOMILLE['total_brl_m']-NEOMILLE['primary_brl_m']
    out={'provider':s.version,'numpy':np.__version__,'finance':{'fee_inputs':FEE,'fee_total':FEE_TOTAL,'fee_changes':fees,'fee_change_rounding':fd-sum(fees.values()),'fund_and_consortia_share_of_net_fee_growth_pct':round(100*(fees['fund_admin']+fees['consortia'])/fd,6),'aum_inputs':AUM,'aum_total':AUM_TOTAL,'aum_qoq':aum_q,'aum_yoy':aum_y,'guaranteed_mpe_approx':list(map(lambda x:round(x,3),g)),'mpme_stock':MPME,'neomille':NEOMILLE,'neomille_secondary_brl_m':secondary,'primary_pct':round(100*1800/2800,6),'secondary_noncontingent_if_max_brl_m':secondary-397,'milling_total_kt':[sum(x[i] for x in NEOMILLE['mills_kt_per_year']) for i in (0,1)],'milling_growth_pct':round(100*(3200/1775-1),6),'ethanol_capacity_growth_pct':87.5,'lightsource_paid_brl_m':153,'lightsource_paid_usd_m':32,'logum_installments_brl_m':[300,160,160],'logum_total_brl_m':620,'dividend_approved_brl_m':15600,'technology_rolling_12m_brl_m':[6800,6800,7200,8200,8600],'guaranteed_disbursement_9m26_brl_m':16100},'profiles':{},'events':[]}
    natal={}
    for ticker,dates in ANCHORS.items():
        for date in dates:
            start=datetime.fromisoformat(date);ts=[start+timedelta(minutes=15*i) for i in range(121)];w=np.array([positions(t) for t in ts]);v=np.array([positions(t,True) for t in ts]);natal[ticker,date]=(w,v);wf,vf=FOCUS[ticker];i,j,a=wf;ws=bool(np.max(np.abs(ang(w[:,i],w[:,j])-a))<=5);i,j,c=vf;vs=bool(((signs(v[:,j])-signs(v[:,i]))%12+1==c).all());out['profiles'][ticker+'@'+date]={'stable_focus':[ws,vs],'W':profile(w,False),'V':profile(v,True)}
    for ticker,date,label in DATES:
        ts=[datetime.fromisoformat(date)+timedelta(hours=3+3*i) for i in range(8)];tw=np.array([positions(t) for t in ts]);tv=np.array([positions(t,True) for t in ts]);row={'ticker':ticker,'date':date,'label':label,'anchors':{}}
        for anchor in ANCHORS[ticker]:
            w,v=natal[ticker,anchor];stable=out['profiles'][ticker+'@'+anchor]['stable_focus'];r={}
            for i,(frame,n,t,f) in enumerate((('W',w,tw,FOCUS[ticker][0]),('V',v,tv,FOCUS[ticker][1]))):
                one=contacts(n,t,frame=='V');z1,z2=f[:2];role={}
                for a in range(2,7):
                    for z in sorted({2,3,4,6,z1,z2}):
                        val=int(one(a,z).sum());role[NAMES[a]+'>'+NAMES[z]]=val
                # If the prior focal natal relation does not survive this anchor, no joint focal mode.
                focus=None
                if stable[i]:
                    x1,x2,y1,y2=[one(a,z) for a in (5,6) for z in (z1,z2)];u=x1|y1;vv=x2|y2;joint=(x1&x2)|(y1&y2);m=np.stack([~u&~vv,u&~vv,~u&vv,u&vv&~joint,joint]);assert (m.sum(axis=0)==1).all();focus={'contact_counts':[int(x.sum()) for x in (x1,x2,y1,y2)],'mode_counts':m.sum(axis=1).tolist()}
                r[frame]={'focal':focus,'role_contacts':role}
            row['anchors'][anchor]=r
        out['events'].append(row)
    return out
def project(out):
    rows=[];profiles={}
    for k,v in out['profiles'].items():
        profiles[k]=v['stable_focus']
    for e in out['events']:
        row=[e['ticker'],e['date'],e['label'],{}]
        for a,v in e['anchors'].items():
            row[3][a]={k:[r['focal'],sorted(x for x,c in r['role_contacts'].items() if c==8),sorted([x,c] for x,c in r['role_contacts'].items() if 0<c<8)] for k,r in v.items()}
        rows.append(row)
    return {'finance':out['finance'],'provider':out['provider'],'numpy':out['numpy'],'stable_focus':profiles,'events':rows,'schema':{'event':['ticker','date','label','anchors'],'frame':['focal','eight_of_eight_contacts','partial_contacts']}}
if __name__=='__main__':
    import sys
    out=main()
    print(json.dumps(project(out) if '--compact' in sys.argv else out,sort_keys=True,separators=(',',':'),allow_nan=False))
