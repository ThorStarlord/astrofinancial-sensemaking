"""Date-only corporate geometry atlas and outcome-blind transit network screen.

Optional research dependencies: NumPy, Swiss Ephemeris (separately permitted).
The CVM-declared dates are candidates, not verified first trades. No market outcomes.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import swisseph as swe

BODIES=("Sun","Moon","Mercury","Venus","Mars","Jupiter","Saturn","Uranus","Neptune","Pluto")
CODES=(swe.SUN,swe.MOON,swe.MERCURY,swe.VENUS,swe.MARS,swe.JUPITER,swe.SATURN,swe.URANUS,swe.NEPTUNE,swe.PLUTO)
SIGNS=("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces")
LORD=(4,3,2,1,0,2,3,4,5,6,6,5)
EXALT=(0,1,5,11,9,3,6)
DRISHTI={0:{7},1:{7},2:{7},3:{7},4:{4,7,8},5:{5,7,9},6:{3,7,10}}
HARMONICS=(1,2,3,4,5,6,7,8,12)
MAJOR={"conjunction":0,"opposition":180,"trine":120,"square":90,"sextile":60}
LABELS={1:"conjunction",2:"opposition",3:"trine",4:"square",6:"sextile"}
MINOR={(5,1):"quintile",(5,2):"biquintile",(7,1):"septile",(7,2):"biseptile",(7,3):"triseptile",
       (8,1):"semisquare",(8,3):"sesquiquadrate",(12,5):"quincunx"}
FROZEN="3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05"
TRANSITS=(1,5,6)
UTC=timezone.utc

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def angular(a,b): return np.abs((a-b+180)%360-180)

def positions(t, indices, sidereal=False):
    t=t.astimezone(UTC)
    jd=swe.julday(t.year,t.month,t.day,t.hour+t.minute/60+t.second/3600,swe.GREG_CAL)
    flags=swe.FLG_MOSEPH|(swe.FLG_SIDEREAL if sidereal else 0)
    values=[]
    for i in indices:
        p,actual=swe.calc_ut(jd,CODES[i],flags)
        if not actual&swe.FLG_MOSEPH or bool(actual&swe.FLG_SIDEREAL)!=sidereal: raise ValueError("Ephemeris flag mismatch")
        if not math.isfinite(p[0]) or not 0<=p[0]<360: raise ValueError("Invalid longitude")
        values.append(p[0])
    return values

def sample(d):
    start=datetime.fromisoformat(d).replace(tzinfo=UTC)
    # Broad 30-hour envelope for Brazilian civil dates; not an asserted historical time zone.
    times=[start+timedelta(minutes=15*i) for i in range(121)]
    t=np.asarray([positions(x,range(10)) for x in times])
    s=np.asarray([positions(x,range(7),True) for x in times])
    return t,s

def sign(x): return np.floor(x/30).astype(int)

def unwrap_range(a):
    mid=a[len(a)//2]; a=mid+(a-mid+180)%360-180
    return [round(float(a.min()),6),round(float(a.max()),6)]

def classification(mask):
    return "stable" if mask.all() else "conditional" if mask.any() else None

def aspect_specs():
    # Primitive angular families only: avoid counting a trine again in H6.
    for h in HARMONICS:
        if h==1:
            yield h,0,"conjunction",0.,5.
            continue
        for k in range(1,h//2+1):
            if math.gcd(h,k)!=1: continue
            if h in LABELS: name=LABELS[h]
            else: name=MINOR.get((h,k))
            if name: yield h,k,name,360*k/h,5. if h in LABELS else 2.

def aspects(t):
    out=[]
    for a,b in itertools.combinations(range(10),2):
        sep=angular(t[:,a],t[:,b])
        for h,k,name,deg,orb in aspect_specs():
            err=np.abs(sep-deg); state=classification(err<=orb)
            if state:
                out.append([BODIES[a],BODIES[b],name,h,round(float(err.min()),6),round(float(err.max()),6),state])
    return out

def vedic(s):
    signs=sign(s); out=[]; lord_paths={}; dignity={}
    for a in range(7):
        poss=sorted(set(map(int,signs[:,a])))
        dignity[BODIES[a]]={SIGNS[i]:("own" if LORD[i]==a else "exaltation" if EXALT[a]==i else "debilitation" if (EXALT[a]+6)%12==i else "other") for i in poss}
        paths=set()
        for row in signs:
            route=[a]
            while True:
                nxt=LORD[row[route[-1]]]
                route.append(nxt)
                if nxt in route[:-1]: break
            paths.add(tuple(BODIES[i] for i in route))
        lord_paths[BODIES[a]]=[list(p) for p in sorted(paths)]
        for b in range(7):
            if a==b: continue
            counts=(signs[:,b]-signs[:,a])%12+1
            state=classification(np.isin(counts,list(DRISHTI[a])))
            if state: out.append([BODIES[a],BODIES[b],sorted(set(map(int,counts))),state])
    return {"directed_full_sign_drishti":out,"sign_lord_paths":lord_paths,"dignity_by_possible_sign":dignity}

def chart(d,t,s):
    pairs=aspects(t); ved=vedic(s)
    # All possible membership values retained, not a noon chart.
    def info(arr):
        return {BODIES[i]:{"sampled_range_deg":unwrap_range(arr[:,i]),"signs":[SIGNS[k] for k in sorted(set(map(int,sign(arr[:,i]))))]} for i in range(arr.shape[1])}
    stable=[p for p in pairs if p[-1]=="stable"]
    major=[p for p in stable if p[2] in MAJOR]
    edges={(p[0],p[1]):p[2] for p in major}
    patterns=[]
    for nodes in itertools.combinations(BODIES,3):
        names=[edges.get((a,b)) for a,b in itertools.combinations(nodes,2)]
        if names.count("trine")==3: patterns.append(["grand_trine",*nodes])
        if names.count("square")==2 and names.count("opposition")==1: patterns.append(["t_square",*nodes])
    return {"date":d,"tropical":info(t),"lahiri_classical":info(s),"western_aspects":pairs,
            "stable_major_patterns":patterns,"vedic":ved}

def mask_counts(mask):
    h=mask[353:496] # original target indices: 21..495; holdout 353..495
    # Count contiguous runs within each reported slice, not independent events.
    def count(x):
        return {"sessions":int(x.sum()),"runs":int(np.count_nonzero(x & ~np.r_[False,x[:-1]]))}
    return {"all":count(mask),"training":count(mask[21:347]),"purge":count(mask[347:353]),"holdout":count(h)}

def contact_mask(trans,natal,angles,orb):
    # require one angular contact type to hold at every sampled natal time
    sep=angular(trans[:,None,None],natal[None,:,:])
    return np.logical_or.reduce([np.max(np.abs(sep-a),axis=1)<=orb for a in angles])

def resonance(t,s,c,sky_t,sky_s):
    stable=[p for p in c["western_aspects"] if p[-1]=="stable" and "Moon" not in p[:2]]
    v_edges=[p for p in c["vedic"]["directed_full_sign_drishti"] if p[-1]=="stable" and "Moon" not in p[:2]]
    groups={"major_support":[p for p in stable if p[2] in ("trine","sextile")],
            "major_tension":[p for p in stable if p[2] in ("square","opposition")],
            "major_conjunction":[p for p in stable if p[2]=="conjunction"]}
    for h in (5,7,8): groups[f"H{h}"]=[p for p in stable if p[3]==h]
    results={}; masks={}
    for j,b in enumerate(TRANSITS):
        name=BODIES[b]; row={}; masks[name]={}
        major=contact_mask(sky_t[:,j],t,list(MAJOR.values()),3.)
        for g,edges in groups.items():
            if g.startswith("H"):
                h=int(g[1:]); angles=[360*k/h for k in range(h//2+1)]
                cm=contact_mask(sky_t[:,j],t,angles,2.)
            else: cm=major
            union=np.zeros(len(sky_t),dtype=bool); by_edge=[]
            for edge in edges:
                a,b2=map(BODIES.index,edge[:2]); m=cm[:,a]&cm[:,b2];union|=m
                n=int(m[353:496].sum())
                if n: by_edge.append([edge[0],edge[1],edge[2],n])
            row[g]={"eligible_edges":len(edges),**mask_counts(union),"holdout_activated_edges":by_edge}
            masks[name][g]=union
        s0=sign(s);ts=sign(sky_s[:,j]); counts=(s0[None,:,:]-ts[:,None,None])%12+1
        cm=np.isin(counts,list(DRISHTI[b])).all(axis=1)
        union=np.zeros(len(sky_s),dtype=bool);by_edge=[]
        for edge in v_edges:
            a,b2=map(BODIES.index,edge[:2]);m=cm[:,a]&cm[:,b2];union|=m
            n=int(m[353:496].sum())
            if n: by_edge.append([edge[0],edge[1],n])
        row["vedic_directed_network"]={"eligible_edges":len(v_edges),**mask_counts(union),"holdout_activated_edges":by_edge}
        masks[name]["vedic_directed_network"]=union
        results[name]=row
    return results,masks

def exclusive(a,b):
    return {"both":mask_counts(a&b),"a_only":mask_counts(a&~b),"b_only":mask_counts(b&~a),"neither":mask_counts(~a&~b)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog",type=Path,required=True);p.add_argument("--supplement",type=Path,required=True)
    p.add_argument("--ephemeris",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    if swe.version!="2.10.03": raise ValueError("Use pinned Swiss Ephemeris")
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    cat=json.loads(args.catalog.read_text()); extra=json.loads(args.supplement.read_text())
    rows=cat["rows"]+extra["issuer_fallbacks"]
    if len(rows)!=76 or len({r["ticker"] for r in rows})!=76 or len({r["cnpj"] for r in rows})!=74:
        raise ValueError("Unexpected index coverage")
    if digest(args.ephemeris)!=FROZEN: raise ValueError("Frozen ephemeris mismatch")
    with args.ephemeris.open(newline="",encoding="utf-8") as f: dates=list(csv.DictReader(f))
    times=[datetime.fromisoformat(r["timestamp"]) for r in dates]
    assert len(times)==501
    sky_t=np.array([positions(t,TRANSITS) for t in times])
    sky_s=np.array([positions(t,TRANSITS,True) for t in times])
    assert np.max(angular(sky_t[:,0],np.array([float(r["moon_deg"]) for r in dates])))<1e-7
    assert np.max(angular(sky_s[:,0],np.array([float(r["moon_lahiri_deg"]) for r in dates])))<1e-7
    by_issuer=defaultdict(list)
    for r in rows: by_issuer[r["cnpj"]].append(r)
    issuers=[]; securities=[]; candidates=[]; wanted={}
    def add(d): wanted.setdefault(d,None); return d
    trading_frequency=Counter(r["declared_trading_start"] for r in rows if r["declared_trading_start"])
    for cnpj,group in sorted(by_issuer.items()):
        assert len({r["constitution"] for r in group})==1
        r=group[0]
        issuers.append({"cnpj":cnpj,"tickers":sorted(x["ticker"] for x in group),"issuer":r["issuer"],"constitution_chart":add(r["constitution"]),"anchor_status":"declared_issuer_date_candidate","source":r.get("source","CVM FCA catalog")})
        for x in group:
            d=x["declared_trading_start"]; flags=[]
            if d:
                if date.fromisoformat(d).weekday()>=5: flags.append("weekend")
                if d<x["constitution"]: flags.append("before_constitution")
                if trading_frequency[d]>1: flags.append("shared_date_across_securities")
                if x["declared_listing_start"]!=d: flags.append("listing_and_trading_dates_differ")
            else: flags.append("missing_qualified_current_fca_row")
            if x["ticker"] in ("BBAS3","PETR3","PETR4"): flags.append("historical_first_trade_not_established")
            securities.append({"ticker":x["ticker"],"cnpj":cnpj,"declared_trading_date_chart":add(d) if d else None,
                               "declared_listing_date":x["declared_listing_start"],"flags":flags,
                               "status":"reported_trading_date_only_not_verified_first_trade"})
    for x in extra["alternative_events"]:
        candidates.append({**x,"chart":add(x["date"])})
    # geometry for every distinct declared event date; no invented times or houses
    for d in sorted(wanted):
        t,s=sample(d);wanted[d]=chart(d,t,s)
    chart_dates={x["constitution_chart"] for x in issuers}
    # All issuer anchors, plus historical alternatives, have exposure screens.
    resonance_dates=chart_dates|{x["chart"] for x in candidates}
    res={}; m={}
    for d in sorted(resonance_dates):
        t,s=sample(d);res[d],m[d]=resonance(t,s,wanted[d],sky_t,sky_s)
    selected={"BBAS3":"1853-08-31","PETR4":"1954-04-02",
              "ITUB4":next(x["constitution"] for x in rows if x["ticker"]=="ITUB4"),
              "PRIO3":next(x["constitution"] for x in rows if x["ticker"]=="PRIO3")}
    contrasts={}
    for a,b in (("BBAS3","PETR4"),("BBAS3","ITUB4"),("PETR4","PRIO3")):
        contrasts[f"{a}:{b}"]={body:{g:exclusive(ma,m[selected[b]][body][g]) for g,ma in groups.items()} for body,groups in m[selected[a]].items()}
    meta={"as_of":"2026-11-30","universe":"B3 Ibovespa Sep-Dec 2026","issuer_count":len(issuers),"security_count":len(securities),
          "distinct_chart_dates":len(wanted),"declared_trading_date_charts":sum(x["declared_trading_date_chart"] is not None for x in securities),
          "alternative_events":len(candidates),"resonance_dates":len(res),"ephemeris_sha256":FROZEN,
          "catalog_sha256":digest(args.catalog),"supplement_sha256":digest(args.supplement),"runner_sha256":digest(Path(__file__)),
          "engine":{"swiss":swe.version,"numpy":np.__version__,"frame":"apparent geocentric ecliptic of date","sidereal":"Lahiri","sample":"00:00 UTC through next-day 06:00 UTC inclusive, 15-minute steps"},
          "sample":{"sessions":501,"training_targets":326,"purge":6,"holdout_targets":143},
          "orbs":{"natal_major_deg":5,"natal_minor_deg":2,"transit_major_deg":3,"transit_minor_deg":2},
          "selected_core_anchors":selected,
          "limits":["Date candidates, not timed natal charts; no houses/angles/Dasha.","Sample stability is not a continuous bound or independent ancient ephemeris certificate.",
                    "Western primitive harmonic aspect geometry is not independent evidence across zodiacs. Vedic directed sign contacts separate.",
                    "No natal Moon activation; uncertain time. Same transiting body must robustly contact both stable natal endpoints.",
                    "No market data/outcome fitting. Current membership not historical panel or future coverage. Counts are exploratory geometry, not prediction."]}
    # Emit compact record lines; retain derived data only. No price data.
    report={"meta":meta,"issuers":issuers,"securities":securities,"alternatives":candidates,"charts":wanted,"resonance":res,"contrasts":contrasts}
    args.output.write_text(json.dumps(report,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    for key,value in [("META",meta),("ISSUERS",issuers),("SECURITIES",securities),("ALTERNATIVES",candidates),("CONTRASTS",contrasts)]:
        print("ATLAS_"+key+" "+json.dumps(value,ensure_ascii=True,separators=(",",":")),flush=True)
    for d,c in wanted.items(): print("ATLAS_CHART "+json.dumps([d,c],ensure_ascii=True,separators=(",",":")),flush=True)
    for d,x in res.items(): print("ATLAS_RESONANCE "+json.dumps([d,x],ensure_ascii=True,separators=(",",":")),flush=True)

if __name__=="__main__": main()
