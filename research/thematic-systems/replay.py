"""Scheduled UK gilt auction geometry, not actual execution or price data."""
from datetime import date, datetime, time, timedelta, timezone
from itertools import combinations
import json
from zoneinfo import ZoneInfo
import swisseph as swe

LORDS = ('Mars','Venus','Mercury','Moon','Sun','Mercury','Venus','Mars','Jupiter','Saturn','Saturn','Jupiter')
FOCUS = (2,5,6,8,10,11)
LOC = (51.51,-0.09)  # rounded City of London reference
DRISHTI = {'Mars':(4,7,8),'Jupiter':(5,7,9),'Saturn':(3,7,10)}
ANGLES = (0,60,90,120,180)


def relation(jd, flag, system):
    cusps, angles = swe.houses_ex(jd,*LOC,system,flag)
    bodies = {}
    for i in range(7 if flag else 10):
        p, flags = swe.calc_ut(jd,i,swe.FLG_MOSEPH|flag)
        if not flags & swe.FLG_MOSEPH or bool(flags & swe.FLG_SIDEREAL) != bool(flag):
            raise ValueError('unexpected ephemeris/frame')
        bodies[swe.get_planet_name(i)] = p[0]
    def house(x):
        if system == b'W':
            return (int(x//30)-int(angles[0]//30))%12+1
        return next(i+1 for i,c in enumerate(cusps) if (x-c)%360 < (cusps[(i+1)%12]-c)%360)
    h = {b:house(x) for b,x in bodies.items()}
    lords = {i+1:LORDS[int(c//30)] for i,c in enumerate(cusps)}
    edge = {i:(lord,h[lord]) for i,lord in lords.items()}
    paths = {}
    for i in FOCUS:
        path = [i]
        while edge[path[-1]][1] not in path:
            path.append(edge[path[-1]][1])
        path.append(edge[path[-1]][1])
        paths[i] = path
    contacts = []
    if flag:
        for a,b in ((a,b) for a in bodies for b in bodies if a!=b):
            n = (int(bodies[b]//30)-int(bodies[a]//30))%12+1
            if n in DRISHTI.get(a,(7,)):
                contacts.append((a,b,n))
    else:
        for a,b in combinations(bodies,2):
            d = abs((bodies[a]-bodies[b]+180)%360-180)
            for k in ANGLES:
                if abs(d-k)<=3:
                    contacts.append((a,b,k))
    # A path of house-lord edges is symbolic topology, not transitive aspect or causality.
    return {'asc':angles[0], 'asc_sign':int(angles[0]//30), 'houses':h,
            'longitudes':bodies,'edges':edge,'paths':paths,'contacts':sorted(contacts)}


def summarize(day, minutes, label):
    samples = []
    for offset in range(0,31,5):
        local = datetime.combine(day,time(0),ZoneInfo('Europe/London'))+timedelta(minutes=minutes+offset)
        utc = local.astimezone(timezone.utc)
        jd = swe.julday(utc.year,utc.month,utc.day,utc.hour+utc.minute/60)
        samples.append({f'{frame}-{sys.decode()}':relation(jd,flag,sys)
                        for frame,flag in [('W',0),('V',swe.FLG_SIDEREAL)] for sys in (b'W',b'P')})
    frames = {}
    for key in samples[0]:
        rows = [s[key] for s in samples]
        center = rows[3]
        frames[key] = {'center':center,'asc_signs':sorted({r['asc_sign'] for r in rows}),
            'stable_edges':{i:center['edges'][i] for i in FOCUS if all(r['edges'][i]==center['edges'][i] for r in rows)},
            'stable_paths':{i:center['paths'][i] for i in FOCUS if all(r['paths'][i]==center['paths'][i] and all(r['edges'][j]==center['edges'][j] for j in center['paths'][i][:-1]) for r in rows)},
            'stable_contacts':sorted(set.intersection(*(set(r['contacts']) for r in rows)))}
    return {'date':str(day),'local_start':f'{minutes//60:02d}:{minutes%60:02d}','label':label,'frames':frames}


def run():
    if swe.version!='2.10.03':
        raise ValueError('unexpected engine version')
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    start,end = date(2022,9,28),date(2022,10,14)
    rows=[]
    for offset in range((end-start).days+1):
        day=start+timedelta(days=offset)
        if day.weekday()>=5:
            continue
        if day>=date(2022,10,11):
            rows.append(summarize(day,14*60+15,'index-linked'))
            rows.append(summarize(day,15*60+15,'conventional'))
        else:
            rows.append(summarize(day,15*60 if day==start else 14*60+15,'conventional'))
    return {'provider':swe.version,'location':LOC,'clock':'published London schedule, not actual executions',
            'samples_per_window':7,'rows':rows}


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
