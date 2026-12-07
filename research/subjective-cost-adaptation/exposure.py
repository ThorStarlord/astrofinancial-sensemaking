"""Collection-window geometry, not respondent exposures or an astrology fit."""
from datetime import datetime,timedelta,timezone
import json
import swisseph as swe

WINDOWS={2023:('2023-10-20','2023-11-05'),2024:('2024-10-18','2024-10-31'),2025:('2025-10-17','2025-10-28')}
ANGLES=(0,60,90,120,180)
BODIES={'Moon':swe.MOON,'Mercury':swe.MERCURY,'Saturn':swe.SATURN}
SIGNS='Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()


def pos(t,flag):
    jd=swe.julday(t.year,t.month,t.day,t.hour+t.minute/60)
    p={}
    for name,b in BODIES.items():
        x,ret=swe.calc_ut(jd,b,swe.FLG_MOSEPH|flag)
        assert ret&swe.FLG_MOSEPH and bool(ret&swe.FLG_SIDEREAL)==bool(flag)
        p[name]=x[0]
    return p


def run():
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    result={}
    for year,(first,last) in WINDOWS.items():
        start=datetime.fromisoformat(first).replace(tzinfo=timezone.utc)
        end=datetime.fromisoformat(last).replace(tzinfo=timezone.utc)+timedelta(hours=36)
        rows=[]
        t=start
        while t<=end:
            w=pos(t,0);v=pos(t,swe.FLG_SIDEREAL)
            wr={};vr={}
            for b in ('Moon','Mercury'):
                d=abs((w[b]-w['Saturn']+180)%360-180)
                k=min(ANGLES,key=lambda a:abs(d-a))
                wr[b]=k if abs(d-k)<=3 else None
                n=(int(v[b]//30)-int(v['Saturn']//30))%12+1
                vr[b]=n if n in (3,7,10) else None
            rows.append({'utc':t.isoformat(),'western':wr,'vedic':vr,'vedic_rashi':{b:SIGNS[int(v[b]//30)] for b in v}})
            t+=timedelta(hours=6)
        counts={}
        for frame in ('western','vedic'):
            counts[frame]={}
            for b in ('Moon','Mercury'):
                vals=[r[frame][b] for r in rows]
                counts[frame][b]={str(k):vals.count(k) for k in sorted(set(vals),key=lambda k:-1 if k is None else k)}
                assert sum(counts[frame][b].values())==len(rows)
        result[str(year)]={'first_local_date':first,'last_local_date':last,'first_utc':start.isoformat(),'last_utc':end.isoformat(),'samples':len(rows),'counts':counts,'vedic_rashis':{b:sorted(set(r['vedic_rashi'][b] for r in rows)) for b in BODIES},'rows':rows}
    return {'provider':swe.version,'method':'Six-hour UTC samples over enlarged whole field-date bounds, not exact roots or individual exposure. Tropical major angular pairs at 3 degrees; Lahiri Shani directed third/seventh/tenth sign-count contacts. No financial or survey data joined.', 'windows':result}


if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
