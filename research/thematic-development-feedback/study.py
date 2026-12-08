"""Replay disclosed resource, valuation and capital feedback; geometry is symbolic context."""
import json
from datetime import datetime, timedelta
import numpy as np
import swisseph as swe

# All reserve volumes mmboe, total includes equity-method investees.
# opening, extensions/discoveries, revisions, sales, production, closing
RES={2023:[10473,237,1262,-155,-894,10921],2024:[10921,2,1329,0,-865,11386],2025:[11386,11,1680,0,-966,12112]}
# consolidated quantities and standardized measure, USD million
STOCK={2023:[10904,145622],2024:[11372,143473],2025:[12095,123233]}
# opening, sale/transfer net production cost, incurred development, purchases/sales,
# extensions/discoveries/recovery, quantity revisions, price/cost changes,
# revised future development cost, discount accretion, tax, other, closing.
DCF={2023:[191524,-49851,10982,-3894,5876,31619,-64004,-16436,19159,20641,5,145622],2024:[145622,-44963,14040,0,7,32645,10185,-23767,14566,-4865,3,143473],2025:[143472,-43213,16786,0,61,34968,-36798,-17984,14353,11594,-6,123233]}
# opening, estimate adjustment, held for sale, use, interest, other, translation, close USDm
DECOM={2024:[23202,9373,-407,-1464,970,27,-5498,26203],2025:[26203,-610,97,-1763,1295,-14,3305,28513]}
# BB Table 38 BRL millions, quarterly: CP, RWA, equity, eligible, transition, deductions,
# credit RWA, market RWA, operational RWA, Tier1, total regulatory capital.
BB={'2025-09-30':[147477,1321763,178573,4100,8018,-43214,1060782,40699,220282,183971,195705], '2025-12-31':[165282,1351829,184878,4100,8018,-31715,1090837,40710,220282,192794,204529], '2026-03-31':[159267,1374409,186994,4100,5345,-37172,1093994,48292,232123,186759,195560], '2026-06-30':[154715,1372716,181822,4100,5345,-36553,1090000,50594,232123,182207,191008], '2026-09-30':[148450,1373970,181827,4000,5345,-42721,1084166,52468,237336,175943,184744]}
# exact Note 30: BRL thousands; same order as above
EXACT={'2025-12-31':[165281946,1351829024,184878402,4100000,8018074,-31714530,1090837455,40709562,220282007,192794046,204528805], '2026-09-30':[148450450,1373969530,181826563,4000000,5345382,-42721495,1084166059,52467622,237335849,175942550,184743619]}
# deductions as positive magnitudes: loss tax assets, intangible, actuarial,
# noncontrolling, investments, goodwill, regulatory difference; BRL thousands
DEDUCT={'2025-12-31':[864385,11970240,17165731,583688,1073292,52779,4415],'2026-09-30':[15325308,13079688,12970879,680158,640337,20547,4578]}
# BB Table 43 credit stock, not new loans (BRL millions): PF, large firms, MPME, government, agro, foreign, total, private securities+guarantees, expanded
LOANS={'2025-09-30':[350416,209207,118540,75566,398790,61827,1214345,64299,1278644],'2026-06-30':[357560,205244,110476,88376,421550,62665,1245872,67286,1313157],'2026-09-30':[357653,208143,108856,90467,403588,66532,1235239,71425,1306664]}
# individual accounting equity (not prudential equity); BRL thousands
EQUITY=[184587758,7425385,-8792036,15061,15928,-1988719,181263377]
EVENTS=[('PETR4','2024-01-26','FY23 reserves disclosure'),('PETR4','2025-01-29','FY24 reserves disclosure'),('PETR4','2026-01-28','FY25 reserves disclosure'),('PETR4','2026-04-08','FY25 annual report announcement'),('BBAS3','2026-06-26','IHCD reschedule disclosure'),('BBAS3','2026-08-12','Q2 results release'),('BBAS3','2026-11-11','Q3 results and guidance release')]
FOCUS={'BBAS3':('1853-08-31',(5,8,90),(6,5,7)),'PETR4':('1954-04-02',(3,8,180),(6,4,3))}
B=(swe.SUN,swe.MOON,swe.MERCURY,swe.VENUS,swe.MARS,swe.JUPITER,swe.SATURN,swe.URANUS,swe.NEPTUNE,swe.PLUTO)
A=(0,60,90,120,180);D={5:(5,7,9),6:(3,7,10)}
def pos(t,ids,sid=False):
    jd=swe.julday(t.year,t.month,t.day,t.hour+t.minute/60,swe.GREG_CAL);out=[]
    for i in ids:
        p,f=swe.calc_ut(jd,B[i],swe.FLG_MOSEPH|(swe.FLG_SIDEREAL if sid else 0))
        assert f&swe.FLG_MOSEPH and bool(f&swe.FLG_SIDEREAL)==sid and 0<=p[0]<360
        out.append(p[0])
    return out
def ang(a,b):return np.abs((a-b+180)%360-180)
def signs(a):return np.floor(a/30).astype(int)
def bridge(r):return r[-1]-sum(r[:-1])
def delta(a,b):return [y-x for x,y in zip(a,b)]
def main():
    assert swe.version=='2.10.03';swe.set_sid_mode(swe.SIDM_LAHIRI)
    out={'provider':swe.version,'numpy':np.__version__,'reserves':{},'standardized':{},'decommission':{},'capital':{},'events':[]}
    for y,r in RES.items():
        assert abs(bridge(r))<=2
        out['reserves'][y]={'input':r,'rounding':bridge(r),'additions':r[1]+r[2],'replacement_pct':round(100*(r[1]+r[2])/-r[4],6),'revision_share_pct':round(100*r[2]/(r[1]+r[2]),6)}
        if y>2023:assert r[0]==RES[y-1][-1]
    out['reserve_conversion_2025']={'undeveloped_open':5514,'additions':1273,'converted':1036,'undeveloped_close':5751,'developed_open':5872,'developed_close':6361,'total_close':12112}
    assert 5514+1273-1036==5751 and 6361+5751==12112
    for y,r in DCF.items():
        assert abs(bridge(r))<=3
        out['standardized'][y]={'input':r,'rounding':bridge(r),'consolidated_reserves':STOCK[y][0],'reported_measure':STOCK[y][1],'measure_usd_per_proved_boe':round(STOCK[y][1]/STOCK[y][0],6),'measure_change':r[-1]-r[0]}
        assert r[-1]==STOCK[y][1]
    for y,r in DECOM.items():
        assert bridge(r)==0
        out['decommission'][y]={'input':r,'change':r[-1]-r[0],'change_ex_translation':r[-1]-r[0]-r[-2]}
    out['decommission_expected_2025']=[2950,2410,2059,1835,1506,17752];assert abs(sum(out['decommission_expected_2025'])-28513)<=1
    for k,r in BB.items():
        assert abs(r[0]-sum(r[2:6]))<=1 and abs(r[1]-sum(r[6:9]))<=1
        out['capital'][k]={'input_million':r,'cet1_pct':round(100*r[0]/r[1],6),'tier1_pct':round(100*r[9]/r[1],6),'total_pct':round(100*r[10]/r[1],6)}
    for k,r in EXACT.items():
        assert r[0]==sum(r[2:6]) and r[1]==sum(r[6:9]);assert -r[5]==sum(DEDUCT[k])
        # illustrative fixed Sep26 minimum-plus-buffer ratios, not an origination capacity estimate
        limits=[r[0]/.08,r[9]/.095,r[10]/.115]
        out['capital'][k].update(exact_thousand=r,deductions_thousand=DEDUCT[k],fixed_ratio_max_rwa_thousand=[round(x,3) for x in limits],binding_index=int(np.argmin(limits)),fixed_ratio_rwa_headroom_thousand=round(min(limits)-r[1],3))
    a,b=EXACT['2025-12-31'],EXACT['2026-09-30'];out['capital_delta_thousand']=delta(a,b);out['deduction_delta_thousand']=delta(DEDUCT['2025-12-31'],DEDUCT['2026-09-30'])
    n=100*(b[0]-a[0])/a[1];d=100*b[0]*(1/b[1]-1/a[1]);assert abs(n+d-100*(b[0]/b[1]-a[0]/a[1]))<1e-10
    out['ratio_bridge_pp']=[round(n,9),round(d,9),round(n+d,9)]
    assert bridge(EQUITY)==0;out['individual_equity_thousand']=EQUITY
    for r in LOANS.values():assert abs(sum(r[:6])-r[6])<=2 and abs(r[6]+r[7]-r[8])<=1
    out['loan_stocks_million']=LOANS;out['loan_qoq_change_million']=delta(LOANS['2026-06-30'],LOANS['2026-09-30']);out['loan_yoy_change_million']=delta(LOANS['2025-09-30'],LOANS['2026-09-30'])
    natal={}
    for t,(date,wf,vf) in FOCUS.items():
        start=datetime.fromisoformat(date);ts=[start+timedelta(minutes=15*i) for i in range(121)];w=np.array([pos(x,range(10)) for x in ts]);v=np.array([pos(x,range(7),True) for x in ts]);i,j,a=wf;assert np.max(np.abs(ang(w[:,i],w[:,j])-a))<=5;i,j,c=vf;assert ((signs(v[:,j])-signs(v[:,i]))%12+1==c).all();natal[t]=w,v
    for t,date,label in EVENTS:
        start=datetime.fromisoformat(date)+timedelta(hours=3);ts=[start+timedelta(hours=3*i) for i in range(8)];tw=np.array([pos(x,range(10)) for x in ts]);tv=np.array([pos(x,range(7),True) for x in ts]);w,v=natal[t];_,wf,vf=FOCUS[t];row={'ticker':t,'date':date,'label':label}
        for k,f in [('W',wf),('V',vf)]:
            cs=[]
            for a in (5,6):
                for z in f[:2]:
                    if k=='W':
                        dis=ang(tw[:,a,None],w[None,:,z]);m=np.logical_or.reduce([np.max(np.abs(dis-x),axis=1)<=3 for x in A])
                    else:m=np.isin((signs(v[None,:,z])-signs(tv[:,a,None]))%12+1,D[a]).all(axis=1)
                    cs.append(m)
            x1,x2,y1,y2=cs;e1=x1|y1;e2=x2|y2;j=(x1&x2)|(y1&y2);m=np.stack([~e1&~e2,e1&~e2,~e1&e2,e1&e2&~j,j]);assert (m.sum(axis=0)==1).all();row[k]={'contact_counts':np.array(cs).sum(axis=1).tolist(),'mode_counts':m.sum(axis=1).tolist()}
        out['events'].append(row)
    return out
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,separators=(',',':'),allow_nan=False))
