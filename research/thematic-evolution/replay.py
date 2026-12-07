"""Research-only daily thematic evolution. No forecast, event-time chart, or price fit."""
import json
import hashlib
from collections import Counter
from datetime import date, timedelta
from itertools import groupby
from pathlib import Path
import sys
import swisseph as swe

START, END = date(2019, 1, 1), date(2025, 12, 31)
SIGNS = 'Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
LORDS = 'Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter'.split()
CLASSICAL = range(7)
PHASES = [(220,223,'hold-2019'),(224,232,'cut-2019-20'),(233,236,'hold-2020-21'),(237,248,'hike-2021-22'),(249,255,'hold-2022-23'),(256,262,'cut-2023-24'),(263,264,'hold-2024'),(265,271,'hike-2024-25'),(272,275,'hold-2025')]


def jd(d, hour):
    return swe.julday(d.year,d.month,d.day,hour)


def sky(d, flag, hour=12):
    out = {}
    for i in range(10) if not flag else CLASSICAL:
        p, ret = swe.calc_ut(jd(d,hour),i,swe.FLG_MOSEPH|swe.FLG_SPEED|flag)
        if not ret & swe.FLG_MOSEPH or bool(ret & swe.FLG_SIDEREAL)!=bool(flag):
            raise ValueError('unexpected ephemeris flags')
        out[swe.get_planet_name(i)] = (p[0],p[3])
    return out


def delta(a,b):
    return (a-b+180)%360-180


def sign(p):
    return int(p[0]//30)


def path(body, p):
    chain = [body]
    while True:
        nxt = LORDS[sign(p[chain[-1]])]
        chain.append(nxt)
        if nxt in chain[:-1]:
            return tuple(chain)


def terminal(chain):
    return tuple(sorted(set(chain[chain.index(chain[-1]):-1])))


def drishti(a,b,p):
    n = (sign(p[b])-sign(p[a]))%12+1
    return n if n in {'Jupiter':(5,7,9),'Saturn':(3,7,10),'Mars':(4,7,8)}.get(a,(7,)) else 0


def rows():
    for n in range((END-START).days+1):
        d = START+timedelta(days=n)
        w,v=sky(d,0),sky(d,swe.FLG_SIDEREAL)
        js=delta(w['Jupiter'][0],w['Saturn'][0])
        su=delta(w['Saturn'][0],w['Uranus'][0])
        a,b=path('Jupiter',v),path('Saturn',v)
        yield {'date':str(d),'js':js,'su':su,
               'jup_saturn_speed_diff':w['Jupiter'][1]-w['Saturn'][1],
               'sat_uranus_speed_diff':w['Saturn'][1]-w['Uranus'][1],
               'js_signs':[SIGNS[sign(w[x])] for x in ('Jupiter','Saturn')],
               'vedic_signs':[SIGNS[sign(v[x])] for x in ('Jupiter','Saturn')],
               'vedic_paths':[a,b], 'vedic_terminal_shared':terminal(a)==terminal(b),
               'vedic_contacts':[drishti('Jupiter','Saturn',v),drishti('Saturn','Jupiter',v)],
               'vedic_mercury_contacts':[drishti('Jupiter','Mercury',v),drishti('Saturn','Mercury',v)]}


def runs(records, key):
    result=[]
    for value, grp in groupby(records,key):
        g=list(grp)
        result.append({'start':g[0]['date'],'end':g[-1]['date'],'days':len(g),'value':value})
    assert sum(r['days'] for r in result)==len(records)
    return result


def aspects(records, key, target, orb):
    def error(r): return abs(abs(r[key])-target)
    out=[]
    for active,grp in groupby(records,lambda r:error(r)<=orb):
        g=list(grp)
        if not active: continue
        near=min(g,key=error)
        # For conjunction use the signed angle; for square use signed magnitude residual.
        def residual(r): return r[key] if target==0 else abs(r[key])-target
        brackets=[]
        for a,b in zip(g,g[1:]):
            if residual(a)==0 or residual(a)*residual(b)<0:
                brackets.append([a['date'],b['date']])
        if residual(g[-1])==0: brackets.append([g[-1]['date'],g[-1]['date']])
        out.append({'start':g[0]['date'],'end':g[-1]['date'],'days':len(g),
                    'closest_sample':near['date'],'residual_deg':round(error(near),6),
                    'exact_pass_brackets':brackets,'left_censored':g[0]==records[0],
                    'right_censored':g[-1]==records[-1]})
    return out


def fixed_house_case():
    # Same March 19 2025 release reference as the prior thematic-interpretation study.
    first=date(2025,3,19)
    out={}
    for frame,flag in [('tropical',0),('Lahiri',swe.FLG_SIDEREAL)]:
        _,a=swe.houses_ex(jd(first,18),38.90,-77.04,b'W',flag)
        rising=int(a[0]//30)
        focus=(2,5,6,8,10,11)
        fixed_lords={h:LORDS[(rising+h-1)%12] for h in focus}
        series=[]
        for i in range((END-first).days+1):
            d=first+timedelta(days=i)
            p=sky(d,flag,18)
            occ=lambda b:(sign(p[b])-rising)%12+1
            series.append({'date':str(d),'carriers':tuple((h,b,occ(b)) for h,b in fixed_lords.items()),'jupiter':occ('Jupiter'),'saturn':occ('Saturn')})
        out[frame]={'ascendant_deg':a[0],'days':len(series),'fixed_lords':fixed_lords,
                    'jupiter':runs(series,lambda r:r['jupiter']),'saturn':runs(series,lambda r:r['saturn']),
                    'carrier_paths':{str(h):runs(series,lambda r:next(e for e in r['carriers'] if e[0]==h)) for h in focus}}
    return out


def run(ledger_path):
    assert swe.version=='2.10.03'
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    raw=json.loads(Path(ledger_path).read_text(encoding='utf-8'))
    meetings=raw['meetings']; assert [x['number'] for x in meetings]==list(range(220,276))
    data=list(rows()); lookup={r['date']:r for r in data}
    assert len(data)==2557 and len(lookup)==len(data)
    states=[]; prior=raw['prior_target_pct']
    for m in meetings:
        r=lookup[m['decision_date']]; x=m['target_pct']
        phase=next(p for a,b,p in PHASES if a<=m['number']<=b)
        states.append({'number':m['number'],'decision_date':m['decision_date'],'effective_date':m['effective_date'],'target_pct':x,
                       'change_pct':round(x-prior,2),'phase':phase,'js_conj3':abs(r['js'])<=3,
                       'js_square3':abs(abs(r['js'])-90)<=3,'su_square3':abs(abs(r['su'])-90)<=3,
                       'vedic_signs':r['vedic_signs'],'vedic_paths':r['vedic_paths'],'vedic_contacts':r['vedic_contacts'],
                       'vedic_terminal_shared':r['vedic_terminal_shared'],'vedic_mercury_contacts':r['vedic_mercury_contacts']})
        prior=x
    groups={}
    for _,_,phase in PHASES:
        ms=[m for m in states if m['phase']==phase]
        groups[phase]={'n':len(ms),'first':ms[0]['decision_date'],'last':ms[-1]['decision_date'],
                       'target_first':ms[0]['target_pct'],'target_last':ms[-1]['target_pct'],
                       **{k:sum(bool(m[k]) for m in ms) for k in ('js_conj3','js_square3','su_square3','vedic_terminal_shared')},
                       'vedic_any_js_contact':sum(any(m['vedic_contacts']) for m in ms),
                       'vedic_both_to_mercury':sum(all(m['vedic_mercury_contacts']) for m in ms)}
    projected=[[m[k] for k in ('number','decision_date','effective_date','target_pct')] for m in meetings]
    compact=json.dumps(projected,separators=(',',':'))
    return {'provider':swe.version,'period':[str(START),str(END)],'daily_reference_utc':'12:00','days':len(data),
            'ledger_projection_sha256':hashlib.sha256(compact.encode()).hexdigest(),
            'western':{f'{key}_{angle}_{orb}':aspects(data,key,angle,orb) for key,angle in [('js',0),('js',90),('su',90)] for orb in (3,6)},
            'vedic':{'sign_and_path_runs':runs(data,lambda r:(r['vedic_signs'],r['vedic_paths'])),
                     'contact_runs':runs(data,lambda r:r['vedic_contacts']),
                     'terminal_runs':runs(data,lambda r:r['vedic_terminal_shared']),
                     'both_to_mercury_runs':[r for r in runs(data,lambda r:all(r['vedic_mercury_contacts'])) if r['value']]},
            'policy_phase_comparison':groups,'meetings':states,'fixed_event_house_activation':fixed_house_case()}


if __name__=='__main__':
    default=Path(__file__).resolve().parents[1]/'agency-institutional-mediation'/'meetings.json'
    print(json.dumps(run(sys.argv[1] if len(sys.argv)>1 else default),indent=2))
