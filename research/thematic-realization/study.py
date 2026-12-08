"""Independent replay of prior focal conventions and document-derived realizations."""
import json
from datetime import datetime, timedelta
import numpy as np
import swisseph as swe

B=('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto')
C=(swe.SUN,swe.MOON,swe.MERCURY,swe.VENUS,swe.MARS,swe.JUPITER,swe.SATURN,swe.URANUS,swe.NEPTUNE,swe.PLUTO)
A=(0,60,90,120,180)
D={5:(5,7,9),6:(3,7,10)}
FOCUS={'BBAS3':('1853-08-31',(5,8,90),(6,5,7)),'PETR4':('1954-04-02',(3,8,180),(6,4,3))}
# Fixed cohort: all named units expected by 2026 in FY2022 20-F. Later vintage entries
# are years from tables; null means already installed, not an inferred prediction.
# Tamandare FY2024 footnote is actual, not a fresh forecast. P-80/P-82 not observed
# started as of Nov 23 disclosure; do not label 2026 a completed year.
PROJECTS=[('Almirante Barroso',150,2023,None,None,None,'2023-05-31'),('Anita Garibaldi',80,2023,None,None,None,'2023-08-16'),('Anna Nery',70,2023,None,None,None,'2023-05-07'),('Sepetiba',180,2023,None,None,None,'2023-12-31'),('Maria Quiteria',100,2024,2025,None,None,'2024-10-15'),('Marechal Duque de Caxias',180,2024,2024,None,None,'2024-10-30'),('Almirante Tamandare',225,2024,2025,None,None,'2025-02-15'),('P-78',180,2025,2025,2025,None,'2025-12-31'),('Alexandre de Gusmao',180,2025,2025,2025,None,'2025-05-24'),('P-79',180,2025,2026,2026,2026,'2026-05-01'),('P-80',225,2026,2026,2027,2027,None),('P-82',225,2026,2027,2027,2027,None)]
# BRL million, BB Análise do Desempenho 3T26 tables 3, 45, 54, 61
BB={'Q3_2025':{'margin':26365,'credit_cost':17928,'ecl_expense':17928,'discounts':1424,'recovery':1424,'net_margin':8437},'Q2_2026':{'margin':27483,'credit_cost':18477,'ecl_expense':18831,'discounts':1510,'recovery':1865,'net_margin':9006},'Q3_2026':{'margin':25982,'credit_cost':21234,'ecl_expense':22064,'discounts':928,'recovery':1758,'net_margin':4748},'9M_2025':{'margin':75327,'credit_cost':43987,'ecl_expense':46368,'discounts':2322,'recovery':4703,'net_margin':31339},'9M_2026':{'margin':80891,'credit_cost':58575,'ecl_expense':57488,'discounts':5942,'recovery':4854,'net_margin':22316}}
AGRO={'2026-06-30':{'total':421550,'regulariza':39341,'stage3':34123,'stage3_allowance':26982,'allowance':43673},'2026-09-30':{'total':403588,'regulariza':40400,'stage3':34441,'stage3_allowance':26425,'allowance':42634}}
EXTRA=[('PETR4','2026-01-02','P-78 disclosure'),('PETR4','2026-11-10','guidance revision'),('PETR4','2026-11-23','business plan / progress disclosure'),('BBAS3','2025-09-05','MP 1314 publication'),('BBAS3','2026-07-15','MP 1376 publication'),('BBAS3','2026-07-23','CMN 5330 decision'),('BBAS3','2026-08-26','program launch'),('BBAS3','2026-09-04','CMN 5340 decision'),('BBAS3','2026-11-11','guidance revision'),('BBAS3','2026-11-12','program progress disclosure')]
MODES=('neither','first_only','second_only','distributed_both','same_body_joint')
def pos(t,ids,sid=False):
    jd=swe.julday(t.year,t.month,t.day,t.hour+t.minute/60,swe.GREG_CAL)
    out=[]
    for i in ids:
        p,f=swe.calc_ut(jd,C[i],swe.FLG_MOSEPH|(swe.FLG_SIDEREAL if sid else 0))
        assert f&swe.FLG_MOSEPH and bool(f&swe.FLG_SIDEREAL)==sid and 0<=p[0]<360
        out.append(p[0])
    return out
def angle(a,b):return np.abs((a-b+180)%360-180)
def sign(a):return np.floor(a/30).astype(int)
def main():
    assert swe.version=='2.10.03';swe.set_sid_mode(swe.SIDM_LAHIRI)
    result={'projects':[],'schedule':{},'bb':{},'agro':{},'events':[],'provider':swe.version,'numpy':np.__version__}
    for name,cap,old,v23,v24,v25,actual in PROJECTS:
        yr=int(actual[:4]) if actual else None
        result['projects'].append([name,cap,old,v23,v24,v25,actual,yr-old if yr else None])
    assert len(PROJECTS)==12 and len({x[0] for x in PROJECTS})==12
    cum_plan=cum_actual=0
    for y in range(2023,2027):
        p=sum(r[1] for r in PROJECTS if r[2]==y)
        a=sum(r[1] for r in PROJECTS if r[-1] and int(r[-1][:4])==y)
        cum_plan+=p;cum_actual+=a
        result['schedule'][str(y)]=[p,a,cum_plan,cum_actual,cum_actual-cum_plan]
    result['due_by_2025']={'same_year':sum(r[-1] is not None and int(r[-1][:4])==r[2] for r in PROJECTS if r[2]<=2025),'late_year':sum(r[-1] is not None and int(r[-1][:4])>r[2] for r in PROJECTS if r[2]<=2025),'not_started':sum(r[-1] is None for r in PROJECTS if r[2]<=2025)}
    for k,r in BB.items():
        component=r['ecl_expense']+r['discounts']-r['recovery']
        assert abs(component-r['credit_cost'])<=1 and abs(r['margin']-r['credit_cost']-r['net_margin'])<=1
        result['bb'][k]={**r,'component_residual':r['credit_cost']-component,'margin_residual':r['net_margin']-(r['margin']-r['credit_cost']),'credit_cost_share_pct':round(100*r['credit_cost']/r['margin'],6)}
    for k,r in AGRO.items():
        result['agro'][k]={**r,'other':r['total']-r['regulariza'],'stage3_share_pct':round(100*r['stage3']/r['total'],6),'stage3_coverage_pct':round(100*r['stage3_allowance']/r['stage3'],6),'allowance_share_pct':round(100*r['allowance']/r['total'],6)}
    result['agro_change']={k:result['agro']['2026-09-30'][k]-result['agro']['2026-06-30'][k] for k in ('total','regulariza','other','stage3','stage3_allowance','allowance')}
    assert result['agro_change']['total']==result['agro_change']['regulariza']+result['agro_change']['other']
    result['q4_implied_guidance_cost_bn']={'previous':[round(65-58.575,3),round(70-58.575,3)],'revised':[round(80-58.575,3),round(83-58.575,3)]}
    natal={}
    for ticker,(d,wedge,vedge) in FOCUS.items():
        start=datetime.fromisoformat(d);ts=[start+timedelta(minutes=15*i) for i in range(121)]
        w=np.array([pos(x,range(10)) for x in ts]);v=np.array([pos(x,range(7),True) for x in ts])
        i,j,a=wedge;assert np.max(np.abs(angle(w[:,i],w[:,j])-a))<=5
        i,j,c=vedge;assert ((sign(v[:,j])-sign(v[:,i]))%12+1==c).all()
        natal[ticker]=w,v
    for ticker,d,label in [('PETR4',r[-1],r[0]+' first oil') for r in PROJECTS if r[-1]]+EXTRA:
        w,v=natal[ticker];_,wf,vf=FOCUS[ticker];t=datetime.fromisoformat(d)+timedelta(hours=3);ts=[t+timedelta(hours=3*i) for i in range(8)]
        tw=np.array([pos(x,range(10)) for x in ts]);tv=np.array([pos(x,range(7),True) for x in ts]);r={'ticker':ticker,'date':d,'label':label}
        for frame,f in [('W',wf),('V',vf)]:
            cs=[]
            for a in (5,6):
                for z in f[:2]:
                    if frame=='W':
                        dist=angle(tw[:,a,None],w[None,:,z]);m=np.logical_or.reduce([np.max(np.abs(dist-x),axis=1)<=3 for x in A])
                    else:m=np.isin((sign(v[None,:,z])-sign(tv[:,a,None]))%12+1,D[a]).all(axis=1)
                    cs.append(m)
            x1,x2,y1,y2=cs;a=x1|y1;b=x2|y2;j=(x1&x2)|(y1&y2);m=np.stack([~a&~b,a&~b,~a&b,a&b&~j,j]);assert (m.sum(axis=0)==1).all()
            r[frame]={'contact_counts':np.array(cs).sum(axis=1).tolist(),'mode_counts':m.sum(axis=1).tolist()}
        result['events'].append(r)
    return result
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,separators=(',',':'),allow_nan=False))
