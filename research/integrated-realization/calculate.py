"""Exploratory 90-day sky calendar, not a market prediction or outcome fit.
Requires separately permitted Swiss Ephemeris 2.10.03 (Moshier).
Sampled calendar windows are not exchange sessions; no price data are read.
"""
from datetime import datetime, timezone, timedelta
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json, sys
import swisseph as swe

START = datetime(2026,12,1,tzinfo=timezone.utc)
END = datetime(2027,3,1,tzinfo=timezone.utc)
BODIES = ('Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto')
SIGNS = 'Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
NAK = 'Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha Purva_Phalguni Uttara_Phalguni Hasta Chitra Swati Vishakha Anuradha Jyeshtha Mula Purva_Ashadha Uttara_Ashadha Shravana Dhanishtha Shatabhisha Purva_Bhadrapada Uttara_Bhadrapada Revati'.split()
assert swe.version == '2.10.03', swe.version
swe.set_sid_mode(swe.SIDM_LAHIRI)
def jd(d): return swe.julday(d.year,d.month,d.day,d.hour+d.minute/60+d.second/3600,swe.GREG_CAL)
def iso(j): return (START+timedelta(days=j-jd(START))).isoformat(timespec='seconds').replace('+00:00','Z')
@lru_cache(maxsize=100000)
def pos(t,b,sid=False):
    a,f=swe.calc_ut(t,b,swe.FLG_MOSEPH|swe.FLG_SPEED|(swe.FLG_SIDEREAL if sid else 0))
    if not f&swe.FLG_MOSEPH or bool(f&swe.FLG_SIDEREAL)!=sid: raise RuntimeError('unexpected engine flag')
    return a[0]%360,a[3]
def signed(a): return (a+180)%360-180
def sep(a,b): return abs(signed(a-b))
def sign(x): return int(x//30)%12
def snap(t,sid=False):
    return {BODIES[i]:{'longitude_deg':round(pos(t,i,sid)[0],6),'sign':SIGNS[sign(pos(t,i,sid)[0])],'speed_deg_per_day':round(pos(t,i,sid)[1],6)} for i in range(7 if sid else 10)}
def bisect(f,a,b):
    fa=f(a)
    for _ in range(40):
        m=(a+b)/2; fm=f(m)
        if (fa<=0)==(fm<=0): a=m; fa=fm
        else: b=m
        if b-a<1/86400: break
    return (a+b)/2
lo,hi=jd(START),jd(END)
grid=[lo+i*.25 for i in range(int((hi-lo)*4)+1)]
def roots(f,angular=False):
    found=[]
    for a,b in zip(grid,grid[1:]):
        x,y=f(a),f(b)
        if x*y<0 and (not angular or abs(x-y)<180): found.append(bisect(f,a,b))
    return found
E=[]
def add(t,frame,kind,**data): E.append({'utc':iso(t),'frame':frame,'kind':kind,**data})
# Tropical Western: slow-pair exact major contacts, all non-luminary stations,
# Sun's cardinal winter ingress. No automatic significance or price direction.
for i in range(2,10):
    for t in roots(lambda t:pos(t,i)[1]):
        add(t,'tropical','station',body=BODIES[i],transition='direct_to_retrograde' if pos(t-.01,i)[1]>0 else 'retrograde_to_direct',longitude_deg=round(pos(t,i)[0],6),sign=SIGNS[sign(pos(t,i)[0])])
for i,k in combinations(range(5,10),2):
    for angle in (0,60,90,120,180,240,270,300):
        for t in roots(lambda t:signed(pos(t,i)[0]-pos(t,k)[0]-angle),True):
            add(t,'tropical','slow_pair_exact',bodies=[BODIES[i],BODIES[k]],angle_deg=min(angle,360-angle))
for t in roots(lambda t:signed(pos(t,0)[0]-270),True):
    add(t,'tropical','solar_ingress',body='Sun',sign='Capricorn')
# Vedic: separately calculated sidereal sign and mansion transitions for
# Jupiter/Saturn and sign transitions for Mars. Stations share geometry.
for i in (4,5,6):
    for k in range(12):
        for t in roots(lambda t:signed(pos(t,i,True)[0]-30*k),True):
            add(t,'lahiri','rashi_boundary',body=BODIES[i],from_sign=SIGNS[sign(pos(t-.02,i,True)[0])],to_sign=SIGNS[sign(pos(t+.02,i,True)[0])])
    if i!=4:
        for k in range(27):
            for t in roots(lambda t:signed(pos(t,i,True)[0]-360*k/27),True):
                add(t,'lahiri','nakshatra_boundary',body=BODIES[i],from_nakshatra=NAK[int(pos(t-.02,i,True)[0]*27/360)],to_nakshatra=NAK[int(pos(t+.02,i,True)[0]*27/360)])
# Eclipse maxima from the installed astronomical implementation, global geometry.
for fn,kind in ((swe.sol_eclipse_when_glob,'solar_eclipse'),(swe.lun_eclipse_when,'lunar_eclipse')):
    fl,ts=fn(lo,swe.FLG_MOSEPH)
    t=ts[0]
    if lo<=t<hi:
        add(t,'shared','eclipse',eclipse_type=kind,flags=fl,sun_tropical_deg=round(pos(t,0)[0],6),moon_tropical_deg=round(pos(t,1)[0],6),sun_lahiri_deg=round(pos(t,0,True)[0],6),moon_lahiri_deg=round(pos(t,1,True)[0],6))
# Date uncertainty envelope retained from the issuer atlas, no natal Moon.
# Preset legal anchors, no selection based on prices. Pair identities taken
# from prior atlas: legal Mars-Pluto trine, Venus-Neptune opposition;
# statutory Jupiter-Saturn trine, Saturn-Uranus square.
anchors=[('1954-04-02',[(4,9,120),(3,8,180)]),('1953-10-03',[(5,6,120),(6,7,90)])]
days=[lo+i+.5 for i in range(90)]
def date_runs(mask):
    out=[]
    for d,v in enumerate(mask):
        if not v: continue
        if d and mask[d-1]: out[-1][1]=(START+timedelta(days=d)).date().isoformat()
        else: out.append([(START+timedelta(days=d)).date().isoformat()]*2)
    return out
contacts=[];vedic=[]
for d,edges in anchors:
    start=jd(datetime.fromisoformat(d).replace(tzinfo=timezone.utc)); nt=[start+i/96 for i in range(121)]
    for p,q,angle in edges:
        pp=[pos(t,p)[0] for t in nt];qq=[pos(t,q)[0] for t in nt]
        deviation=max(abs(sep(a,b)-angle) for a,b in zip(pp,qq))
        assert deviation<=5,(d,p,q,deviation)
        # Same transit must contact both endpoints, each with a fixed major angle across all samples.
        for tr in (5,6):
            mask=[];pairs=[]
            for t in days:
                x=pos(t,tr)[0]
                a=[k for k in (0,60,90,120,180) if max(abs(sep(x,v)-k) for v in pp)<=3]
                b=[k for k in (0,60,90,120,180) if max(abs(sep(x,v)-k) for v in qq)<=3]
                mask.append(bool(a and b));pairs+= [f'{x}/{y}' for x in a for y in b]
            contacts.append({'anchor':d,'natal_edge':[BODIES[p],BODIES[q],angle],'max_natal_deviation_deg':round(deviation,6),'transit':BODIES[tr],'active_days':sum(mask),'runs':date_runs(mask),'endpoint_angle_pairs':sorted(set(pairs))})
    # Vedic gochar: directed sign contacts to natal Venus, Mars, Saturn, Sun;
    # first establish sampled sign stability. Not an inherited financial timing rule.
    for b in (0,3,4,6):
        signs=set(sign(pos(t,b,True)[0]) for t in nt)
        if len(signs)!=1: continue
        ns=next(iter(signs))
        for tr,offsets in ((5,(4,6,8)),(6,(2,6,9)),(4,(3,6,7))):
            hits=[]
            for t in days:
                k=(ns-sign(pos(t,tr,True)[0]))%12; hits.append(k if k in offsets else None)
            if any(k is not None for k in hits):
                vedic.append({'anchor':d,'target':BODIES[b],'natal_sign':SIGNS[ns],'transit':BODIES[tr],'inclusive_counts':sorted(set(k+1 for k in hits if k is not None)),'active_days':sum(k is not None for k in hits),'runs':date_runs([k is not None for k in hits])})
# Broader cycle context for the observed January slow-pair sextile. Each
# pass belongs to one repeated configuration episode, not independent trials.
cycle_start=jd(datetime(2025,1,1,tzinfo=timezone.utc)); cycle_end=jd(datetime(2028,1,1,tzinfo=timezone.utc))
cycle_grid=[cycle_start+i*.5 for i in range(int((cycle_end-cycle_start)*2)+1)]
slow_passes=[]
for ang in (60,300):
    f=lambda t:signed(pos(t,7)[0]-pos(t,8)[0]-ang)
    for a,b in zip(cycle_grid,cycle_grid[1:]):
        x,y=f(a),f(b)
        if x*y<0 and abs(x-y)<180: slow_passes.append(iso(bisect(f,a,b)))
slow_passes.sort()
# Cross-market timing demonstration: same UTC date, declared illustrative
# reference times, not verified exchange closes or historical market data.
refs=[('Asia',6.5),('Europe',16.5),('Brazil',20),('US',21)]
examples=[]
for i in range(90):
    t=lo+i; s=[(label,SIGNS[sign(pos(t+h/24,1)[0])],SIGNS[sign(pos(t+h/24,1,True)[0])]) for label,h in refs]
    if len({x[1] for x in s})>1 or len({x[2] for x in s})>1: examples.append({'date':(START+timedelta(days=i)).date().isoformat(),'reference_signs':s})
result={'engine':swe.version,'time_scale':'UTC treated as UT; date reference, not exchange close','frame':'apparent geocentric ecliptic of date; sidereal Lahiri separately calculated','start_utc':START.isoformat(),'end_exclusive_utc':END.isoformat(),'grid_hours':6,'roots':'sign-changing brackets bisected to about one second; rounded UTC; no completeness guarantee for tangencies','snapshot_as_of_utc':'2026-11-30T20:00:00Z','snapshot_tropical':snap(jd(datetime(2026,11,30,20,tzinfo=timezone.utc))), 'snapshot_lahiri':snap(jd(datetime(2026,11,30,20,tzinfo=timezone.utc)),True),'events':sorted(E,key=lambda x:x['utc']),'uranus_neptune_sextile_2025_2027':slow_passes,'natal_joint_contacts':contacts,'vedic_gochar':vedic,'reference_time_example_count':len(examples),'reference_time_examples':examples,'reference_utc_hours':refs,'limits':['No price inputs or outcome fit','Sampled uncertainty envelope; no exact natal time, no houses or Dasha','Daily noon UTC sampling can miss short contacts; durations are not independent trials','Sidereal convention not independently validated for these epochs','Astronomy calculations are not financial predictions']}
Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n')
print('events',len(E),'reference-time differing days',len(examples));print('snapshot',[(b,x['sign']) for b,x in result['snapshot_tropical'].items()],[(b,x['sign']) for b,x in result['snapshot_lahiri'].items()]);print('events',json.dumps(result['events'],indent=1));print('joint contacts',json.dumps(contacts,indent=1));print('vedic',json.dumps(vedic,indent=1));print('first time examples',examples[:3])
