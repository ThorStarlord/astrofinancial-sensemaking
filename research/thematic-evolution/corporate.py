"""Longitudinal activation of two pre-existing, date-qualified issuer relationships."""
from datetime import date, timedelta
import json
import numpy as np
import swisseph as swe
from replay import START, END, jd, sky, runs

CASES = {'BBAS3': (date(1853,8,31), ('Jupiter','Neptune',90), ('Saturn','Jupiter',7)),
         'PETR4': (date(1954,4,2), ('Venus','Neptune',180), ('Saturn','Mars',3))}
IDS = {swe.get_planet_name(i):i for i in range(10)}
MAJOR = np.array([0,60,90,120,180])
DRISHTI={'Jupiter':(5,7,9),'Saturn':(3,7,10)}


def pos(j, body, flag):
    p, ret=swe.calc_ut(j,IDS[body],swe.FLG_MOSEPH|flag)
    if not ret & swe.FLG_MOSEPH or bool(ret&swe.FLG_SIDEREAL)!=bool(flag):
        raise ValueError('unexpected flags')
    return p[0]


def distance(a,b): return np.abs((a-b+180)%360-180)


def robust_types(transit,natal):
    err=np.abs(distance(transit,natal)[:,None]-MAJOR[None,:])
    return tuple(int(k) for k in MAJOR[np.all(err<=3,axis=0)])


def summarize(records):
    active=[r for r in runs(records,lambda r:r['state']) if r['value']]
    return {'active_days':sum(r['days'] for r in active),'typed_runs':active,
            'binary_runs':[r for r in runs(records,lambda r:bool(r['state'])) if r['value']]}


def main():
    assert swe.version=='2.10.03'
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    dates=[START+timedelta(days=i) for i in range((END-START).days+1)]
    transits={str(d):{frame:{b:pos(jd(d,12),b,flag) for b in DRISHTI}
                      for frame,flag in [('western',0),('vedic',swe.FLG_SIDEREAL)]} for d in dates}
    result={}
    for ticker,(anchor,w,v) in CASES.items():
        samples=[jd(anchor,0)+i/96 for i in range(121)]
        wa,wb=[np.array([pos(j,b,0) for j in samples]) for b in w[:2]]
        deviation=float(np.max(np.abs(distance(wa,wb)-w[2])))
        assert deviation<=5
        sa,sb=[{int(pos(j,b,swe.FLG_SIDEREAL)//30) for j in samples} for b in v[:2]]
        assert len(sa)==len(sb)==1
        a,b=next(iter(sa)),next(iter(sb)); assert (b-a)%12+1==v[2]
        assert v[2] in DRISHTI[v[0]]
        item={'anchor':str(anchor),'western_edge':w,'max_sampled_natal_residual':deviation,
              'vedic_edge':v,'vedic_endpoint_sign_indices':[a,b],'transits':{}}
        for t,contacts in DRISHTI.items():
            wrows=[];vrows=[]
            for d in dates:
                ds=str(d); p=transits[ds]
                wa_types=robust_types(p['western'][t],wa); wb_types=robust_types(p['western'][t],wb)
                wrows.append({'date':ds,'state':(wa_types[0],wb_types[0]) if wa_types and wb_types else ()})
                ts=int(p['vedic'][t]//30); ca,cb=(a-ts)%12+1,(b-ts)%12+1
                vrows.append({'date':ds,'state':(ca,cb) if ca in contacts and cb in contacts else ()})
            item['transits'][t]={'western':summarize(wrows),'vedic':summarize(vrows),
                                 'vedic_geometrically_possible':any((a-ts)%12+1 in contacts and (b-ts)%12+1 in contacts for ts in range(12))}
        result[ticker]=item
    print(json.dumps({'provider':swe.version,'samples_per_natal_anchor':121,'daily_dates':len(dates),'cases':result},indent=2))


if __name__=='__main__': main()
