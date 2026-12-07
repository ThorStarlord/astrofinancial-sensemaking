"""Retrospective public-data bridges and independent symbolic geometry; no causal fit."""
from datetime import date, datetime, timedelta, timezone
from itertools import groupby
from zoneinfo import ZoneInfo
import json
import swisseph as swe

# Wednesday levels, not week averages, USD million. Last column total loans.
H41 = [
    ('2023-03-08',4581,0,0,0,10628,15209),
    ('2023-03-15',152853,11943,142800,4,10549,318148),
    ('2023-03-22',110248,53669,179800,4,10469,354191),
    ('2023-03-29',88157,64403,180100,3,10005,342667),
    ('2023-04-05',69705,79021,174609,0,9115,332449),
]
# Treasury constant-maturity par yield in percentage points, historical table;
# consecutive published observations March 1 through March 23.
YIELDS = [
    ('2023-03-01',4.89,4.01),('2023-03-02',4.89,4.08),('2023-03-03',4.86,3.97),
    ('2023-03-06',4.89,3.98),('2023-03-07',5.00,3.97),('2023-03-08',5.05,3.98),
    ('2023-03-09',4.90,3.93),('2023-03-10',4.60,3.70),('2023-03-13',4.03,3.55),
    ('2023-03-14',4.20,3.64),('2023-03-15',3.93,3.51),('2023-03-16',4.14,3.56),
    ('2023-03-17',3.81,3.39),('2023-03-20',3.92,3.47),('2023-03-21',4.17,3.59),
    ('2023-03-22',3.96,3.48),('2023-03-23',3.76,3.38),
]
# Dates selected by institutional roles, not angular proximity. Two distinct
# announcements on March 12 share the same published time and reference city.
EVENTS = [
    ('FOMC_pre','2023-02-01T14:00'),
    ('joint_deposit_protection','2023-03-12T18:15'),
    ('BTFP_announcement','2023-03-12T18:15'),
    ('H41_first','2023-03-16T16:30'),
    ('FOMC_crisis','2023-03-22T14:00'),
    ('H41_second','2023-03-23T16:30'),
    ('H41_third','2023-03-30T16:30'),
    ('H41_fourth','2023-04-06T16:30'),
    ('FOMC_post','2023-05-03T14:00'),
]
BODIES = ['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto']
IDS = {b:i for i,b in enumerate(BODIES)}
SIGNS = 'Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
LORDS = 'Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter'.split()
CONTACTS = {'Jupiter':(5,7,9),'Saturn':(3,7,10),'Mars':(4,7,8)}
PAIRS = [('Mercury','Saturn'),('Mercury','Neptune'),('Mercury','Mars'),('Jupiter','Saturn')]
ANGLES = (0,60,90,120,180)


def utc(s):
    return datetime.fromisoformat(s).replace(tzinfo=ZoneInfo('America/New_York')).astimezone(timezone.utc)


def jd(t):
    return swe.julday(t.year,t.month,t.day,t.hour+t.minute/60+t.second/3600)


def sign(x): return int(x//30)


def sky(t,flag):
    p={}
    for b in BODIES[:7] if flag else BODIES:
        raw,ret=swe.calc_ut(jd(t),IDS[b],swe.FLG_MOSEPH|swe.FLG_SPEED|flag)
        assert ret&swe.FLG_MOSEPH and bool(ret&swe.FLG_SIDEREAL)==bool(flag)
        p[b]=raw[0]
    return p


def distance(a,b): return abs((a-b+180)%360-180)


def path(b,p):
    chain=[b]
    while True:
        nxt=LORDS[sign(p[chain[-1]])]
        chain.append(nxt)
        if nxt in chain[:-1]: return chain


def geometry(t):
    w,v=sky(t,0),sky(t,swe.FLG_SIDEREAL)
    angles={}
    for a,b in PAIRS:
        d=distance(w[a],w[b]);k=min(ANGLES,key=lambda x:abs(x-d))
        angles[a+'_'+b]={'separation_deg':round(d,6),'nearest_major':k,'residual_deg':round(abs(d-k),6),'active_3deg':abs(d-k)<=3}
    vcontacts={}
    for b,c in CONTACTS.items():
        n=(sign(v['Mercury'])-sign(v[b]))%12+1
        vcontacts[b]=n if n in c else 0
    return {'western':angles,'vedic_to_Budha':vcontacts,
            'vedic_Budha_path':path('Mercury',v),'vedic_Budha_sign':SIGNS[sign(v['Mercury'])]}


def houses(t,flag):
    _,a=swe.houses_ex(jd(t),38.90,-77.04,b'W',flag)
    rising=sign(a[0]);p=sky(t,flag)
    h={b:(sign(x)-rising)%12+1 for b,x in p.items()}
    paths={str(k):[LORDS[(rising+k-1)%12],h[LORDS[(rising+k-1)%12]]] for k in (2,3,7,8,10,11,12)}
    return {'ascendant_deg':round(a[0],6),'ascendant_sign':SIGNS[rising],
            'Mercury_house':h['Mercury'],'Saturn_house':h['Saturn'],'Jupiter_house':h['Jupiter'],'paths':paths}


def runs(rows,key):
    out=[]
    for val,g in groupby(rows,key):
        seq=list(g);out.append({'start':seq[0]['date'],'end':seq[-1]['date'],'days':len(seq),'state':val})
    assert sum(r['days'] for r in out)==len(rows)
    return out


def main():
    assert swe.version=='2.10.03';swe.set_sid_mode(swe.SIDM_LAHIRI)
    finance=[]
    for d,p,b,o,s,pp,total in H41:
        subtotal=p+b;res=total-(p+b+o+s+pp)
        assert abs(res)<=1
        finance.append({'date':d,'primary':p,'btfp':b,'other_credit':o,'primary_plus_btfp':subtotal,
                        'selected_three':subtotal+o,'loans_total':total,'rounding_residual':res})
    diffs=[]
    for a,b in zip(finance,finance[1:]):
        delta={k:b[k]-a[k] for k in ['primary','btfp','other_credit','primary_plus_btfp','selected_three','loans_total']}
        assert delta['primary']+delta['btfp']==delta['primary_plus_btfp']
        assert delta['primary_plus_btfp']+delta['other_credit']==delta['selected_three']
        diffs.append({'from':a['date'],'to':b['date'],**delta})
    yields=[]
    for i,(d,y2,y10) in enumerate(YIELDS):
        yields.append({'date':d,'2y_pct':y2,'10y_pct':y10,'10y_minus_2y_bp':round(100*(y10-y2)),
                       'delta_2y_bp':None if i==0 else round(100*(y2-YIELDS[i-1][1])),
                       'delta_10y_bp':None if i==0 else round(100*(y10-YIELDS[i-1][2]))})
    assert len(yields)==17 and len({r['date'] for r in yields})==17
    daily=[]
    d=date(2023,3,1)
    while d<=date(2023,4,6):
        t=datetime(d.year,d.month,d.day,12,tzinfo=timezone.utc)
        daily.append({'date':str(d),**geometry(t)});d+=timedelta(days=1)
    assert len(daily)==37
    w_runs={a+'_'+b:[r for r in runs(daily,lambda r:r['western'][a+'_'+b]['nearest_major'] if r['western'][a+'_'+b]['active_3deg'] else None) if r['state'] is not None] for a,b in PAIRS}
    v_runs=runs(daily,lambda r:[r['vedic_Budha_sign'],r['vedic_to_Budha'],r['vedic_Budha_path']])
    ev={}
    for name,clock in EVENTS:
        t=utc(clock);row={'utc':t.isoformat(),'sky':geometry(t),'frames':{}}
        for frame,flag in [('tropical',0),('lahiri',swe.FLG_SIDEREAL)]:
            samples=[houses(t+timedelta(minutes=m),flag) for m in range(-15,16,5)]
            center=samples[3]
            row['frames'][frame]={'center':center,'sample_rising_signs':sorted(set(x['ascendant_sign'] for x in samples)),
                                  'stable_paths':[k for k in center['paths'] if all(x['paths'][k]==center['paths'][k] for x in samples)]}
        ev[name]=row
    assert ev['joint_deposit_protection']==ev['BTFP_announcement']
    result={'provider':swe.version,'financial_stock_rows':finance,'weekly_changes':diffs,'treasury_yields':yields,
            'daily_dates':len(daily),'daily':daily,'western_active_runs':w_runs,'vedic_typed_runs':v_runs,
            'events':ev,'distinct_release_instants':len({r['utc'] for r in ev.values()}),'co_timed_event_equality':True}
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__': main()
