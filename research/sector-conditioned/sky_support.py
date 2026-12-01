"""Outcome-blind geometry at a fixed UTC clock; no market data."""
import json,hashlib,collections
import swisseph as swe
import exchange_calendars as xc
from datetime import timedelta,date
if swe.version!="2.10.03" or xc.__version__!="4.13.1":raise ValueError("Version guard")
swe.set_sid_mode(swe.SIDM_LAHIRI)
days=[x.date() for x in xc.get_calendar("BVMF",start="2026-12-01",end="2028-01-10").sessions_in_range("2027-01-01","2027-12-31")]
def lon(jd,body,sid=False):
    flags=swe.FLG_MOSEPH|(swe.FLG_SIDEREAL if sid else 0);p,actual=swe.calc_ut(jd,body,flags)
    if not actual&swe.FLG_MOSEPH or bool(actual&swe.FLG_SIDEREAL)!=sid:raise ValueError("Unexpected ephemeris flags")
    return p[0]%360
rows=[]
for d in days:
    jd=swe.julday(d.year,d.month,d.day,12,swe.GREG_CAL)
    sun=lon(jd,swe.SUN);moon=lon(jd,swe.MOON);ms=lon(jd,swe.MOON,True);ss=lon(jd,swe.SATURN,True)
    phase=(moon-sun)%360
    western=int(moon//30) in (1,4,7,10)
    vedic=(int(ms//30)-int(ss//30))%12 in (2,6,9)
    rows.append({"date":str(d),"clock":"12:00Z","moon_tropical_deg":round(moon,9),"moon_lahiri_deg":round(ms,9),"saturn_lahiri_deg":round(ss,9),"phase_deg":round(phase,9),"western_fixed":western,"vedic_saturn_moon_drishti":vedic,"tithi_instantaneous":int(phase//12)+1})
cells=collections.Counter(("W" if x["western_fixed"] else "w")+("V" if x["vedic_saturn_moon_drishti"] else "v") for x in rows)
def episodes(key):
    runs=[];run=[]
    for x in rows:
        if x[key]:run.append(x["date"])
        elif run:runs.append(run);run=[]
    if run:runs.append(run)
    return {"exposure_sessions":sum(map(len,runs)),"session_runs":len(runs),"run_lengths":list(map(len,runs)),"max_run":max(map(len,runs),default=0)}
result={"period":"2027 calendar candidate","geometry":"Swiss Ephemeris 2.10.03 Moshier geocentric apparent ecliptic of date; Lahiri; 12 UTC","calendar":"exchange_calendars BVMF 4.13.1 scheduled candidate, actual schedule to review","n":len(rows),"cells":dict(cells),"western":episodes("western_fixed"),"vedic":episodes("vedic_saturn_moon_drishti"),"months":{f"2027-{m:02}":dict(collections.Counter(("W" if x["western_fixed"] else "w")+("V" if x["vedic_saturn_moon_drishti"] else "v") for x in rows if x["date"].startswith(f"2027-{m:02}"))) for m in range(1,13)},"calendar_rows":rows}
print("SKY_RESULT "+json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
