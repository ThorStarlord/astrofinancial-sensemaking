"""Independent event reference geometry, no market input."""
import json
from pathlib import Path
from datetime import datetime,timedelta,timezone
import swisseph as s
if s.version!="2.10.03":raise ValueError("Version")
s.set_sid_mode(s.SIDM_LAHIRI)
def pos(j,b,sid=False):
    flags=s.FLG_MOSEPH|(s.FLG_SIDEREAL if sid else 0);p,f=s.calc_ut(j,b,flags)
    if not f&s.FLG_MOSEPH or bool(f&s.FLG_SIDEREAL)!=sid:raise ValueError("Flags")
    return p[0]%360
rows=[]
for e in json.loads((Path(__file__).parent/"events.json").read_text())["events"]:
    d=datetime.fromisoformat(e["date"]).replace(tzinfo=timezone.utc)
    instants=[d+timedelta(hours=21,minutes=30)] if e["kind"]=="copom" else [d+timedelta(hours=3),d+timedelta(hours=12),d+timedelta(hours=26,minutes=59)]
    for t in instants:
        jd=s.julday(t.year,t.month,t.day,t.hour+t.minute/60,s.GREG_CAL)
        w={k:pos(jd,b) for k,b in [("moon",s.MOON),("mercury",s.MERCURY),("saturn",s.SATURN)]}
        v={k:pos(jd,b,True) for k,b in [("moon",s.MOON),("mercury",s.MERCURY),("saturn",s.SATURN)]}
        a=abs((w["mercury"]-w["saturn"]+180)%360-180)
        rows.append({"id":e["id"],"utc":t.isoformat(),"western":w,"vedic":v,"fixed_moon":int(w["moon"]//30) in (1,4,7,10),"mercury_saturn_angle":a,"mercury_saturn_hard_6deg":min(abs(a-k) for k in (0,90,180))<=6,"saturn_to_mercury":(int(v["mercury"]//30)-int(v["saturn"]//30))%12 in (2,6,9),"saturn_to_moon":(int(v["moon"]//30)-int(v["saturn"]//30))%12 in (2,6,9)})
print("GEOMETRY_RESULT "+json.dumps({"method":"Swiss 2.10.03 Moshier; tropical and Lahiri geocentric apparent; minimum/reference not actual release time","rows":rows},sort_keys=True,allow_nan=False),flush=True)
