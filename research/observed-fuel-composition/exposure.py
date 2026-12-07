"""Calendar-day geometry for E30/E32 policy dates, not an exposure fit."""
from datetime import datetime, timedelta, timezone
import json
import swisseph as swe

DATES=('2025-08-01','2026-07-14','2026-07-30','2026-08-01')
BODIES={'Mercury':swe.MERCURY,'Venus':swe.VENUS,'Jupiter':swe.JUPITER,'Saturn':swe.SATURN}
ANGLES=(0,60,90,120,180)

def position(t, sidereal):
    u=t.astimezone(timezone.utc)
    jd=swe.julday(u.year,u.month,u.day,u.hour+u.minute/60)
    flag=swe.FLG_MOSEPH | (swe.FLG_SIDEREAL if sidereal else 0)
    p={}
    for name,body in BODIES.items():
        x,ret=swe.calc_ut(jd,body,flag)
        assert ret&swe.FLG_MOSEPH and bool(ret&swe.FLG_SIDEREAL)==sidereal
        p[name]=x[0]
    return p

def run():
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    z=timezone(timedelta(hours=-3))
    days={}
    for d in DATES:
        start=datetime.fromisoformat(d).replace(tzinfo=z)
        rows=[]
        for h in range(0,24,3):
            t=start+timedelta(hours=h);w=position(t,False);v=position(t,True)
            west={};vedic={}
            for b in ('Mercury','Venus','Jupiter'):
                a=abs((w[b]-w['Saturn']+180)%360-180)
                k=min(ANGLES,key=lambda x:abs(a-x))
                west[b]={'angle':k if abs(a-k)<=3 else None,'residual_deg':abs(a-k)}
                n=(int(v[b]//30)-int(v['Saturn']//30))%12+1
                vedic['Saturn_to_'+b]=n if n in (3,7,10) else None
            n=(int(v['Saturn']//30)-int(v['Jupiter']//30))%12+1
            vedic['Jupiter_to_Saturn']=n if n in (5,7,9) else None
            rows.append({'local':t.isoformat(),'western':west,'vedic':vedic,'tropical':w,'lahiri':v})
        days[d]={'samples':len(rows),'western_active':{b:sum(r['western'][b]['angle'] is not None for r in rows) for b in ('Mercury','Venus','Jupiter')},'vedic_active':{b:sum(r['vedic'][b] is not None for r in rows) for b in rows[0]['vedic']},'rows':rows}
    return {'provider':swe.version,'method':'Moshier apparent geocentric; tropical 3-degree major aspect and separate Lahiri directed sign contacts. Eight samples per local calendar day, not exact event instants.','days':days}

if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))
