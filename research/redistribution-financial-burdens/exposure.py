"""Date-window geometry only; no chart of an individual or causal test."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import swisseph as swe

EVENTS = {
    '2025-03-12': ['MP 1292 dated'],
    '2025-03-21': ['Worker credit launch'],
    '2025-06-25': ['CNPE blend resolution dated'],
    '2025-07-02': ['CNPE resolution publication'],
    '2025-07-24': ['Law 15179 dated', 'ANP public consultation announcement'],
    '2025-08-01': ['E30 effective date'],
}
BODIES = {'Mercury': swe.MERCURY, 'Venus': swe.VENUS, 'Jupiter': swe.JUPITER, 'Saturn': swe.SATURN}
ASPECTS = (0, 60, 90, 120, 180)
SIGNS = ('Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces')


def positions(t, sidereal):
    jd = swe.julday(t.year, t.month, t.day, t.hour + t.minute / 60)
    flags = swe.FLG_MOSEPH | (swe.FLG_SIDEREAL if sidereal else 0)
    result = {}
    for name, body in BODIES.items():
        x, actual = swe.calc_ut(jd, body, flags)
        assert actual & swe.FLG_MOSEPH
        assert bool(actual & swe.FLG_SIDEREAL) == sidereal
        result[name] = x[0] % 360
    return result


def evaluate():
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    records = []
    for date, events in EVENTS.items():
        start = datetime.fromisoformat(date).replace(tzinfo=timezone(timedelta(hours=-3)))
        samples = []
        for h in range(0,24,3):
            t = (start + timedelta(hours=h)).astimezone(timezone.utc)
            w, v = positions(t, False), positions(t, True)
            signs = {n: int(x // 30) for n,x in v.items()}
            western = {}
            for n in ('Mercury','Venus','Jupiter'):
                dist = abs((w[n]-w['Saturn']+180)%360-180)
                a = min(ASPECTS,key=lambda x: abs(x-dist))
                western[n] = {'nearest_aspect_deg':a,'orb_deg':round(abs(dist-a),6),'active':abs(dist-a)<=3}
            directed = {}
            for n in ('Mercury','Venus','Jupiter'):
                house = (signs[n]-signs['Saturn'])%12+1
                directed['Saturn_to_'+n] = {'count':house,'active':house in (3,7,10)}
            house = (signs['Saturn']-signs['Jupiter'])%12+1
            directed['Jupiter_to_Saturn'] = {'count':house,'active':house in (5,7,9)}
            samples.append({'utc':t.isoformat(),'western':western,'vedic':directed,'lahiri_signs':{n:SIGNS[s] for n,s in signs.items()}})
        records.append({'date':date,'events':events,'samples':samples,'western_counts':{n:sum(s['western'][n]['active'] for s in samples) for n in ('Mercury','Venus','Jupiter')},'vedic_counts':{n:sum(s['vedic'][n]['active'] for s in samples) for n in samples[0]['vedic']}})
    return {'engine':swe.version,'ephemeris':'Moshier','sidereal':'Lahiri','local_offset':'-03:00','step_hours':3,'sample_count':sum(len(r['samples']) for r in records),'records':records,'scope':'Calendar dates only, no exact event times, houses, human exposure, or predictive inference.'}


if __name__ == '__main__':
    result = evaluate()
    Path(__file__).with_name('exposure-result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'engine':result['engine'],'sample_count':result['sample_count'],'records':[{k:v for k,v in r.items() if k!='samples'} for r in result['records']]},indent=2))
