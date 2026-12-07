"""Descriptive financial bridges and date-only natal-contact replay. No fitted model."""
from datetime import date, timedelta
import json
from pathlib import Path
import sys
import swisseph as swe

# Input units: BRL million for BB; USD million for quarterly PETR; BRL million for annual PETR.
# Managerial cost magnitude, expected-loss/old provision, discounts, old impairment, recoveries.
BB = {
    '2024Q4': [26791,9263,10185,386,620,1927],
    '2025Q1': [23881,10152,11067,374,0,1289],
    '2025Q2': [25061,15908,17374,525,0,1991],
    '2025Q3': [26365,17928,17928,1424,0,1424],
    '2025Q4': [27801,17959,19036,700,0,1777],
    '2026Q1': [27426,18865,16593,3503,0,1232],
}
BB_ANNUAL = {'2024':[103944,35698,41422,2020,1754,9499],
             '2025':[103128,61947,65405,3022,0,6480]}
# Retrospectively reprocessed NPL and new NPL; not a cohort transition panel.
BB_QUALITY = {'2024Q4':[3.16,13.33], '2025Q1':[3.63,14.29],
              '2025Q2':[3.96,15.78], '2025Q3':[4.51,17.99], '2025Q4':[5.17,24.46]}
# Operating cash, company policy FCF (USD million).
PETR = {'2024Q1':[9386,6547], '2024Q2':[9087,6148], '2024Q3':[11307,6857], '2024Q4':[8204,3766],
        '2025Q1':[8498,4536], '2025Q2':[7531,3445], '2025Q3':[9856,4967], '2025Q4':[10162,3580],
        '2026Q1':[8399,3855], '2026Q2':[12250,7659]}
# BRL million: OCF, signed PP&E/intangible cash, signed equity cash, FCF.
PETR_ANNUAL = {'2024':[204037,-79856,-127,124054], '2025':[200333,-108714,16,91635]}
# USD million, same FCF definition, six-month disclosure comparison.
PETR_HALF = {'2025H1':[16029,-8046,-2,7981], '2026H1':[20649,-9072,-63,11514]}
# PRIO consolidated BRL thousand: OCF, PP&E, intangible, oil/gas acquisition, financing, FX, cash change.
PRIO = {'2024':[9669485,-3603021,-12764,-11198500,5830780,971976,1657956],
        '2025':[8171569,-5428983,0,-11766046,8873301,-444909,-595068]}
# ITUB IFRS impaired loans BRL million: opening, additions, writeoffs, payoffs, ending.
ITUB = {'2024':[60237,56381,-31307,-30180,55131], '2025':[55131,73214,-33300,-47208,47837]}
CASES = {'BBAS3':('1853-08-31',('Jupiter','Neptune',90),('Saturn','Jupiter',7)),
         'PETR4':('1954-04-02',('Venus','Neptune',180),('Saturn','Mars',3)),
         'PETR4_publication':('1954-04-03',('Venus','Neptune',180),('Saturn','Mars',3))}
IDS = {swe.get_planet_name(i):i for i in range(10)}
ANGLES = (0,60,90,120,180)
DRISHTI = {'Jupiter':(5,7,9), 'Saturn':(3,7,10)}
GUIDANCE_DATES = ('2025-05-15','2025-08-14','2025-11-12','2026-02-11')


def pos(j,b,flag):
    p,ret=swe.calc_ut(j,IDS[b],swe.FLG_MOSEPH|flag)
    if not ret&swe.FLG_MOSEPH or bool(ret&swe.FLG_SIDEREAL)!=bool(flag):
        raise ValueError('unexpected ephemeris flags')
    return p[0]


def jd(d,h): return swe.julday(d.year,d.month,d.day,h)
def dist(a,b): return abs((a-b+180)%360-180)
def robust(x,ns): return any(all(abs(dist(x,n)-k)<=3 for n in ns) for k in ANGLES)
def qname(d): return f'{d.year}Q{(d.month-1)//3+1}'


def bank(rows):
    out={}
    for k,(gross,cost,loss,discount,impair,recovery) in rows.items():
        res=cost-(loss+discount+impair-recovery)
        assert abs(res)<=1, (k,res)
        out[k]={'gross_margin':gross,'credit_cost':cost,'loss':loss,'discount':discount,'impairment':impair,
                'recovery':recovery,'rounding_residual':res,'gross_minus_cost':gross-cost,
                'cost_share_pct':round(100*cost/gross,4)}
    return out


def cash_bridge(rows):
    out={}
    for k,(ocf,ppe,equity,fcf) in rows.items():
        assert ocf+ppe+equity==fcf
        out[k]={'ocf':ocf,'ppe_intangibles_signed':ppe,'equity_signed':equity,'fcf':fcf}
    return out


def geometry():
    assert swe.version=='2.10.03'; swe.set_sid_mode(swe.SIDM_LAHIRI)
    start,end=date(2024,1,1),date(2026,6,30)
    dates=[start+timedelta(days=i) for i in range((end-start).days+1)]
    assert len(dates)==912
    sky={str(d):{f:{b:pos(jd(d,12),b,flag) for b in ('Jupiter','Saturn')}
                 for f,flag in [('W',0),('V',swe.FLG_SIDEREAL)]} for d in dates}
    result={}
    for name,(anchor,w,v) in CASES.items():
        j0=jd(date.fromisoformat(anchor),0); js=[j0+i/96 for i in range(121)]
        a,b=[[pos(j,x,0) for j in js] for x in w[:2]]
        residual=max(abs(dist(x,y)-w[2]) for x,y in zip(a,b)); assert residual<=5
        sa,sb=[{int(pos(j,x,swe.FLG_SIDEREAL)//30) for j in js} for x in v[:2]]
        assert len(sa)==len(sb)==1
        va,vb=next(iter(sa)),next(iter(sb));assert (vb-va)%12+1==v[2] and v[2] in DRISHTI[v[0]]
        daily={};possible={}
        for d in dates:
            r={}
            for carrier,contacts in DRISHTI.items():
                x=sky[str(d)]['W'][carrier]; s=int(sky[str(d)]['V'][carrier]//30)
                r['W_'+carrier]=robust(x,a) and robust(x,b)
                r['V_'+carrier]=((va-s)%12+1 in contacts and (vb-s)%12+1 in contacts)
                possible['V_'+carrier]=any((va-t)%12+1 in contacts and (vb-t)%12+1 in contacts for t in range(12))
                assert possible['V_'+carrier] or not r['V_'+carrier]
            daily[str(d)]=r
        quarters={}
        for d in dates:
            q=quarters.setdefault(qname(d),{'days':0,'W_Jupiter':0,'W_Saturn':0,'V_Jupiter':0,'V_Saturn':0})
            q['days']+=1
            for k,vv in daily[str(d)].items(): q[k]+=int(vv)
        assert sum(q['days'] for q in quarters.values())==len(dates)
        result[name]={'anchor':anchor,'max_natal_residual_deg':round(residual,6),'vedic_sign_indices':[va,vb],
                      'vedic_joint_possible':possible,'quarters':quarters,'guidance_date_noon':{d:daily[d] for d in GUIDANCE_DATES}}
    return result


def verify_prior(geo, prior):
    keys={'BBAS3':{'W_Jupiter':'BB_W_J','W_Saturn':'BB_W_S','V_Jupiter':'BB_V_J','V_Saturn':'BB_V_S'},
          'PETR4':{'W_Jupiter':'PETR_W_J','W_Saturn':'PETR_W_S','V_Jupiter':'PETR_V_J','V_Saturn':'PETR_V_S'}}
    count=0
    for row in prior['quarters']:
        r=dict(zip(prior['quarter_columns'],row)); q=r['period']
        if not q.startswith(('2024','2025')): continue
        for name,ks in keys.items():
            for key,source in ks.items():
                assert geo[name]['quarters'][q][key]==r[source], (name,q,key)
                count+=1
    assert count==64
    return count


def main():
    bank_annual=bank(BB_ANNUAL); bank_quarter=bank(BB)
    bb_delta={k:bank_annual['2025'][k]-bank_annual['2024'][k] for k in bank_annual['2024']}
    annual=cash_bridge(PETR_ANNUAL); half=cash_bridge(PETR_HALF)
    annual_delta={k:annual['2025'][k]-annual['2024'][k] for k in annual['2024']}
    half_delta={k:half['2026H1'][k]-half['2025H1'][k] for k in half['2025H1']}
    for y,vals in [('2024',(37984,23318)),('2025',(36047,16528))]:
        assert tuple(sum(r[i] for k,r in PETR.items() if k.startswith(y)) for i in range(2))==vals
    prio={}
    for y,(ocf,ppe,intang,acq,fin,fx,chg) in PRIO.items():
        subtotal=ocf+ppe+intang
        assert subtotal+acq+fin+fx==chg
        prio[y]={'ocf':ocf,'after_ppe_intangibles':subtotal,'after_acquisitions':subtotal+acq,'cash_change':chg}
    for y,(op,add,wo,pay,ending) in ITUB.items(): assert op+add+wo+pay==ending
    geo=geometry(); result={'provider':swe.version,'bb_annual':bank_annual,'bb_annual_change':bb_delta,
             'bb_quarter':bank_quarter,'bb_quality_reprocessed':BB_QUALITY,
             'petrobras_quarter_usd_million':{k:{'ocf':a,'fcf':b,'combined_investment_deduction':a-b} for k,(a,b) in PETR.items()},
             'petrobras_annual_brl_million':annual,'petrobras_annual_change_brl_million':annual_delta,
             'petrobras_half_usd_million':half,'petrobras_half_change_usd_million':half_delta,
             'prio_brl_thousand':prio,'itub_impaired_stock_brl_million':ITUB,'geometry':geo}
    default=Path(__file__).resolve().parents[1]/'integrated-bb-petrobras-longitudinal'/'witness.json'
    prior=Path(sys.argv[1]) if len(sys.argv)>1 else default
    if prior.exists(): result['prior_quarter_count_checks']=verify_prior(geo,json.loads(prior.read_text()))
    else: result['prior_quarter_count_checks']=None
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__': main()
