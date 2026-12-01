"""Outcome-independent reference geometry for seven completed 2026 meetings."""
import json
from pathlib import Path
from datetime import datetime
import swisseph as s
if s.version!="2.10.03":raise ValueError("Version")
s.set_sid_mode(s.SIDM_LAHIRI)
def lon(j,b,sid=False):
    flags=s.FLG_MOSEPH|(s.FLG_SIDEREAL if sid else 0);p,f=s.calc_ut(j,b,flags)
    if not f&s.FLG_MOSEPH or bool(f&s.FLG_SIDEREAL)!=sid:raise ValueError("Flags")
    return p[0]%360
rows=[]
for m in json.loads((Path(__file__).parent/"meetings.json").read_text())["meetings"]:
    if m["number"]<276:continue
    d=datetime.fromisoformat(m["decision_date"]);j=s.julday(d.year,d.month,d.day,21.5,s.GREG_CAL)
    w={k:lon(j,b) for k,b in [("moon",s.MOON),("mercury",s.MERCURY),("saturn",s.SATURN)]}
    v={k:lon(j,b,True) for k,b in [("moon",s.MOON),("mercury",s.MERCURY),("saturn",s.SATURN)]}
    a=abs((w["mercury"]-w["saturn"]+180)%360-180)
    rows.append({"number":m["number"],"reference":m["decision_date"]+"T21:30:00Z","western":w,"vedic":v,"fixed_moon":int(w["moon"]//30) in (1,4,7,10),"mercury_saturn_angle":a,"hard_6deg":min(abs(a-k) for k in (0,90,180))<=6,"saturn_to_mercury":(int(v["mercury"]//30)-int(v["saturn"]//30))%12 in (2,6,9),"saturn_to_moon":(int(v["moon"]//30)-int(v["saturn"]//30))%12 in (2,6,9)})
print("GEOMETRY_RESULT "+json.dumps({"method":"Swiss Ephemeris 2.10.03 Moshier apparent geocentric; Lahiri; reference only","rows":rows},sort_keys=True,allow_nan=False),flush=True)
