"""Research-only historical reference geometry. Requires optional pyswisseph==2.10.3.2 (engine 2.10.03).
Print observations, not charts of authenticated announcement times or market signals.
"""
import json
from datetime import datetime, timezone, timedelta
import swisseph as swe

DATES = ('2022-09-22','2022-09-23','2022-09-28','2022-10-10','2022-10-11','2022-10-14','2023-01-12')
BODIES = dict(sun=swe.SUN, moon=swe.MOON, mercury=swe.MERCURY, venus=swe.VENUS, mars=swe.MARS, jupiter=swe.JUPITER, saturn=swe.SATURN, uranus=swe.URANUS, neptune=swe.NEPTUNE, pluto=swe.PLUTO)
CLASSICAL = tuple(BODIES)[:7]
SIGNS = 'Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
LORDS = 'mars venus mercury moon sun mercury venus mars jupiter saturn saturn jupiter'.split()
NAKS = 'Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha Purva-Phalguni Uttara-Phalguni Hasta Chitra Swati Vishakha Anuradha Jyeshtha Mula Purva-Ashadha Uttara-Ashadha Shravana Dhanishtha Shatabhisha Purva-Bhadrapada Uttara-Bhadrapada Revati'.split()
ASPECTS = {0:'conjunction',60:'sextile',90:'square',120:'trine',180:'opposition'}
DRISHTI = {'mars':(4,7,8),'jupiter':(5,7,9),'saturn':(3,7,10)}
FLAGS = swe.FLG_MOSEPH | swe.FLG_SPEED
swe.set_sid_mode(swe.SIDM_LAHIRI)


def sample(date, h):
    t = datetime.fromisoformat(date).replace(tzinfo=timezone.utc) + timedelta(hours=h)
    jd = swe.julday(t.year,t.month,t.day,t.hour+t.minute/60+t.second/3600)
    frames = {}
    for frame, flags in [('western', FLAGS),('vedic', FLAGS | swe.FLG_SIDEREAL)]:
        result = {}
        for name, body in BODIES.items():
            if frame=='vedic' and name not in CLASSICAL:
                continue
            x, returned = swe.calc_ut(jd,body,flags)
            if not returned & swe.FLG_MOSEPH or bool(returned&swe.FLG_SIDEREAL) != (frame=='vedic'):
                raise ValueError('unexpected ephemeris/frame')
            result[name]=(x[0],x[3])
        frames[frame]=result
    return frames


def sign(x):
    return int((x%360)//30)


def distance(a,b):
    return abs((a-b+180)%360-180)


def pair_aspects(frame):
    found={}
    names=list(frame)
    for i,a in enumerate(names):
        for b in names[i+1:]:
            d=distance(frame[a][0],frame[b][0])
            angle=min(ASPECTS,key=lambda x:abs(d-x))
            if abs(d-angle)<=6:
                found[(a,b,ASPECTS[angle])]=abs(d-angle)
    return found


def vedic_contacts(frame):
    return {(a,b,count) for a in frame for b in frame if a!=b
            for count in [((sign(frame[b][0])-sign(frame[a][0]))%12)+1]
            if count in DRISHTI.get(a,(7,))}


def lunar(frame):
    m,s=frame['moon'][0],frame['sun'][0]
    n=int(m/(360/27))
    p=int((m%(360/27))/(360/108))+1
    return {'moon_sign':SIGNS[sign(m)],'nakshatra':NAKS[n],'pada':p,'tithi':int(((m-s)%360)//12)+1}


def main():
    if swe.version != '2.10.03':
        raise ValueError('unexpected Swiss Ephemeris version')
    rows=[]
    for date in DATES:
        grid=[sample(date,h) for h in range(25)]
        w,v=grid[12]['western'],grid[12]['vedic']
        aps=pair_aspects(w)
        allaps=[pair_aspects(g['western']) for g in grid]
        contacts=vedic_contacts(v)
        allcontacts=[vedic_contacts(g['vedic']) for g in grid]
        lv=lunar(v)
        lv_samples=[lunar(g['vedic']) for g in grid]
        rows.append({'date':date,'reference_utc':date+'T12:00:00Z',
             'western':{k:{'longitude':round(x[0],6),'speed_deg_per_day':round(x[1],6),'sign':SIGNS[sign(x[0])]} for k,x in w.items()},
             'western_aspects':[{'pair':[a,b],'aspect':asp,'orb':round(orb,6),'all_hourly_samples':all((a,b,asp) in z for z in allaps)} for (a,b,asp),orb in aps.items()],
             'vedic':{k:{'longitude':round(x[0],6),'speed_deg_per_day':round(x[1],6),'sign':SIGNS[sign(x[0])],'sign_lord':LORDS[sign(x[0])]} for k,x in v.items()},
             'vedic_contacts':[{'from':a,'to':b,'inclusive_count':c,'all_hourly_samples':all((a,b,c) in z for z in allcontacts)} for a,b,c in sorted(contacts)],
             'lunar':lv,'lunar_hourly_values':{k:sorted(set(z[k] for z in lv_samples)) for k in lv},
             'western_sign_hourly_changes':{k:sorted({SIGNS[sign(z['western'][k][0])] for z in grid}) for k in w if len({sign(z['western'][k][0]) for z in grid})>1},
             'vedic_sign_hourly_changes':{k:sorted({SIGNS[sign(z['vedic'][k][0])] for z in grid}) for k in v if len({sign(z['vedic'][k][0]) for z in grid})>1}})
    start=datetime.fromisoformat(DATES[0])
    slow=[]
    for i in range(23):
        date=(start+timedelta(days=i)).date().isoformat()
        w=sample(date,12)['western']
        slow.append(abs(distance(w['saturn'][0],w['uranus'][0])-90))
    print(json.dumps({'engine':'Swiss Ephemeris '+swe.version+' Moshier, apparent geocentric; UTC approximates UT; Lahiri separately calculated; noon UTC and hourly date sensitivity; not event timestamps',
                      'rows':rows,'slow_square_daily_samples':{'n':len(slow),'min_orb':min(slow),'max_orb':max(slow)},
                      'jan12_mars_speed_samples':{str(h):sample('2023-01-12',h)['western']['mars'][1] for h in (0,6,12,18,24)}},indent=2))


if __name__=='__main__':
    main()
