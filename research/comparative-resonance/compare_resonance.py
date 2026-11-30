"""Longitudinal and cross-chart resonance, independent of market outcomes.

Reuses the executed atlas' date envelope and aspect/drishti semantics.
2016-2025 BVMF dates at 21:00 UTC reference (not claimed historical close).
"""
import csv
import hashlib
import itertools
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, time, timezone
from pathlib import Path

import exchange_calendars as xc
import numpy as np
import swisseph as swe

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"corporate-natal-resonance"))
import calculate_atlas as old

AS_OF="2026-11-30"
CORE={"BBAS3":"1853-08-31","PETR4":"1954-04-02","ITUB4":"1943-09-09","PRIO3":"2008-10-13"}
ALTERNATIVES={"BBAS3_declared":"1808-10-12","PETR4_declared":"1953-10-03","ITUB4_association":"2008-11-03"}
STATE={
    "Republic_proclamation":{"date":"1889-11-15","event":"Provisional federal republic, Decree 1","source":"https://www.planalto.gov.br/ccivil_03/decreto/1851-1899/d0001.htm"},
    "Constitution_1988":{"date":"1988-10-05","event":"Promulgation of current constitutional order","source":"https://www4.planalto.gov.br/legislacao/legis-federal/constituicao"},
    "Empire_constitution":{"date":"1824-03-25","event":"Imperial constitutional order, contextual historical alternative","source":"https://www2.camara.leg.br/legin/fed/consti/1824-1899/constituicao-35041-25-marco-1824-532540-norma-pl.html"}
}
BODY=old.BODIES
TRANSITS=(1,5,6)
MAJOR=tuple(old.MAJOR.values())
GROUPS={"support":{"trine","sextile"},"challenge":{"square","opposition"},"conjunction":{"conjunction"},
        "H5":{"quintile","biquintile"},"H7":{"septile","biseptile","triseptile"},"H8":{"semisquare","sesquiquadrate"}}
PAIRS=(("BBAS3","PETR4"),("BBAS3","ITUB4"),("PETR4","PRIO3"))
UTC=timezone.utc

def emit(key,obj): print(key+" "+json.dumps(obj,ensure_ascii=True,separators=(",",":"),allow_nan=False),flush=True)

def candidates(data):
    """Retain per-issuer and declared security-date charts, reuse unchanged atlas dates."""
    previous={}
    for i in range(1,4):
        previous.update(json.loads((ROOT/"corporate-natal-resonance"/f"charts-{i}.json").read_text(encoding="utf-8")))
    dates=set()
    for x in data["rows"]:
        dates.add(x["constitution"])
        if x["declared_trading_start"]: dates.add(x["declared_trading_start"])
    if len(dates)>1000: raise ValueError("Bounded atlas scope exceeded")
    for d in sorted(dates):
        if d in previous: c=previous[d]
        else:
            t,s=old.sample(d);c=old.chart(d,t,s)
        # Preserve full prior output format, including stable and conditional edges.
        emit("WIDE_CHART",[d,c])
    emit("WIDE_META",{"dates":len(dates),"reused_dates":len(dates&previous.keys()),"new_dates":len(dates-previous.keys())})

def synastry(a,b):
    # Both charts' unknown date-times vary independently. 121 x 121 samples.
    at,as_=a;bt,bs=b
    w=[];v=[]
    for i,j in itertools.product(range(10),repeat=2):
        sep=old.angular(at[:,i,None],bt[None,:,j])
        for h,k,name,deg,orb in old.aspect_specs():
            err=np.abs(sep-deg);status=old.classification(err<=orb)
            if status:
                w.append([BODY[i],BODY[j],name,h,round(float(err.min()),6),round(float(err.max()),6),status])
    for label,x,y in (("A_to_B",as_,bs),("B_to_A",bs,as_)):
        xs=old.sign(x);ys=old.sign(y)
        for i,j in itertools.product(range(7),repeat=2):
            counts=(ys[None,:,j]-xs[:,i,None])%12+1
            status=old.classification(np.isin(counts,list(old.DRISHTI[i])))
            if status:v.append([label,BODY[i],BODY[j],sorted(set(map(int,counts.ravel()))),status])
    return {"western":w,"vedic":v}

def windows():
    if xc.__version__!="4.13.1" or swe.version!="2.10.03" or np.__version__!="2.3.5":raise ValueError("Use pinned versions")
    days=xc.get_calendar("BVMF",start="2015-01-01",end="2026-01-01").sessions_in_range("2016-01-04","2025-12-30")
    dates=[str(d.date()) for d in days]
    times=[datetime.combine(d.date(),time(21),UTC) for d in days]
    return dates,np.asarray([old.positions(t,TRANSITS) for t in times]),np.asarray([old.positions(t,TRANSITS,True) for t in times])

def runs(mask):
    return int(np.count_nonzero(mask & ~np.r_[False,mask[:-1]]))

def counts(mask,dates):
    masks={"all":np.ones(len(dates),dtype=bool),"2016_2022":np.array([d<"2023-01-01" for d in dates]),"2023_2025":np.array([d>="2023-01-01" for d in dates])}
    out={}
    for name,part in masks.items():
        y=mask[part]
        years=sorted({d[:4] for d,x in zip(dates,part&mask) if x})
        out[name]={"sessions":int(y.sum()),"runs":runs(y),"active_years":years}
    return out

def group_angles(g):
    if g.startswith("H"):
        n=int(g[1:]);return [360*k/n for k in range(n//2+1)],2.
    return MAJOR,3.

def contacts(t,s,sky_t,sky_s):
    western={};vedic={}
    for g in GROUPS:
        angles,orb=group_angles(g)
        western[g]=[old.contact_mask(sky_t[:,j],t,angles,orb) for j in range(3)]
    for j,b in enumerate(TRANSITS):
        counts_=(old.sign(s)[None,:,:]-old.sign(sky_s[:,j])[:,None,None])%12+1
        vedic[j]=np.isin(counts_,list(old.DRISHTI[b])).all(axis=1)
    return western,[vedic[j] for j in range(3)]

def edge_masks(ca,cb,edges,dates,unordered=True):
    """One body contacting both endpoints vs two distinct bodies across endpoints.

    Split-only is calculated at the SAME edge, then union across edges; finally
    subtract any single-body whole-edge activation in that group/session.
    """
    n=len(dates);same=np.zeros(n,bool);split=np.zeros(n,bool)
    per_body=[np.zeros(n,bool) for _ in range(3)]
    per_pair={p:np.zeros(n,bool) for p in itertools.combinations(range(3),2)}
    for a,b in edges:
        for j in range(3):
            m=ca[j][:,a]&cb[j][:,b];same|=m;per_body[j]|=m
        for j,k in per_pair:
            m=(ca[j][:,a]&cb[k][:,b])|(ca[k][:,a]&cb[j][:,b])
            split|=m;per_pair[j,k]|=m
    both=same&split;split_only=split&~same
    out={"eligible_edges":len(edges),"single_body":counts(same,dates),"distributed":counts(split,dates),
         "distributed_only":counts(split_only,dates),"overlap":counts(both,dates),
         "individual":{BODY[TRANSITS[j]]:counts(m,dates) for j,m in enumerate(per_body)},
         "distinct_pairs":{BODY[TRANSITS[j]]+"+"+BODY[TRANSITS[k]]:counts(m,dates) for (j,k),m in per_pair.items()}}
    return out,{"single_body":same,"distributed":split,"distributed_only":split_only,**{BODY[TRANSITS[j]]:m for j,m in enumerate(per_body)}}

def stable_natal(chart):
    w=[p for p in chart["western_aspects"] if p[-1]=="stable" and "Moon" not in p[:2]]
    v=[p for p in chart["vedic"]["directed_full_sign_drishti"] if p[-1]=="stable" and "Moon" not in p[:2]]
    return {g:[(BODY.index(p[0]),BODY.index(p[1])) for p in w if p[2] in names] for g,names in GROUPS.items()}|{"vedic":[(BODY.index(p[0]),BODY.index(p[1])) for p in v]}

def contrasts(m1,m2,dates):
    return {"both":counts(m1&m2,dates),"a_only":counts(m1&~m2,dates),"b_only":counts(m2&~m1,dates),"neither":counts(~m1&~m2,dates)}

def main():
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    data=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    candidates(data)
    dates,sky_t,sky_s=windows()
    anchor=CORE|ALTERNATIVES|{k:v["date"] for k,v in STATE.items()}
    charts={};samples={};contact={};result={};masks={}
    for key,d in anchor.items():
        t,s=old.sample(d);samples[key]=(t,s);charts[key]=old.chart(d,t,s)
        c,v=contacts(t,s,sky_t,sky_s);contact[key]=c|{"vedic":v}
        result[key]={};masks[key]={}
        for g,edges in stable_natal(charts[key]).items():
            a=contact[key][g]
            result[key][g],masks[key][g]=edge_masks(a,a,edges,dates)
        emit("LONG_RESULT",[key,result[key]])
        emit("ANCHOR_CHART",[key,charts[key]])
    comparisons={}
    for a,b in PAIRS:
        comparisons[a+":"+b]={}
        for g in masks[a]:
            comparisons[a+":"+b][g]={k:contrasts(m,masks[b][g][k],dates) for k,m in masks[a][g].items()}
    # Same definition for changed-anchor comparisons, without selecting by outcomes.
    for a,b in (("BBAS3","BBAS3_declared"),("PETR4","PETR4_declared"),("ITUB4","ITUB4_association")):
        comparisons[a+":"+b]={g:{k:contrasts(m,masks[b][g][k],dates) for k,m in masks[a][g].items()} for g in masks[a]}
    for name,value in comparisons.items():emit("LONG_CONTRAST",[name,value])
    for a,b in [*PAIRS,*[(st,x) for st in STATE for x in CORE]]:
        sy=synastry(samples[a],samples[b])
        # Screen inter-chart Western edge activation, with no natal Moon endpoint.
        w=[p for p in sy["western"] if p[-1]=="stable" and "Moon" not in p[:2]]
        activation={}
        for g,names in GROUPS.items():
            edges=[(BODY.index(p[0]),BODY.index(p[1])) for p in w if p[2] in names]
            activation[g],_=edge_masks(contact[a][g],contact[b][g],edges,dates)
        # Vedic directed cross-chart contacts are directional and retain both orientations.
        ved=[]
        for direction,p,q,_,status in sy["vedic"]:
            if status!="stable" or "Moon" in (p,q):continue
            i,j=BODY.index(p),BODY.index(q)
            ved.append((i,j) if direction=="A_to_B" else (j,i))
        activation["vedic"],_=edge_masks(contact[a]["vedic"],contact[b]["vedic"],sorted(set(ved)),dates)
        emit("SYNASTRY",[a+":"+b,sy])
        emit("CROSS_ACTIVATION",[a+":"+b,activation])
    meta={"reference_dates":{"first":dates[0],"last":dates[-1],"total":len(dates),"2016_2022":sum(d<"2023-01-01" for d in dates),"2023_2025":sum(d>="2023-01-01" for d in dates)},
          "date_hash":hashlib.sha256(("\n".join(dates)+"\n").encode()).hexdigest(),
          "reference_instant":"21:00 UTC on BVMF session dates; not verified exchange close",
          "anchors":anchor,"state_sources":STATE,"selected_pairs":PAIRS,
          "versions":{"swiss":swe.version,"numpy":np.__version__,"calendar":xc.__version__},
          "script_sha256":old.digest(Path(__file__)),
          "natal_method_sha256":old.digest(ROOT/"corporate-natal-resonance"/"calculate_atlas.py"),
          "catalog_sha256":old.digest(Path(sys.argv[1])),
          "limits":["No returns, no market panel or predictive claims. Current ownership and constituent data do not establish historical membership.",
                    "Dates sampled independently for synastry, not exact event moments; cross-epoch tropical frames of date are a symbolic comparison convention.",
                    "State constitutions are institutional-event candidates, not a unique national birth.",
                    "Different transiting bodies can contact separate endpoints; distributed-only excludes any same-group single-body activation that session.",
                    "Contiguous runs are not independent cycles; no test of statistical power. 2023-2025 is a geometry comparison window, not a newly reserved financial holdout."]}
    emit("LONG_META",meta)

if __name__=="__main__": main()
