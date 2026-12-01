"""Condition existing corporate-resonance geometry on actual lagged macro contexts."""
import bisect, hashlib, json, math, sys, urllib.parse, urllib.request
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
import numpy as np
import swisseph as swe

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"comparative-resonance"))
import compare_resonance as cr
from compare_resonance import old

def acquire(code):
    values={};receipts=[]
    for first,last in [("01/01/2015","31/12/2020"),("01/01/2021","31/12/2025")]:
        url=f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?"+urllib.parse.urlencode({"formato":"json","dataInicial":first,"dataFinal":last})
        req=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"AstrofinancialSensemakingContextResearch/0.5"})
        with urllib.request.urlopen(req,timeout=40) as resp:
            raw=resp.read(2_000_001);status=resp.status
        if status!=200 or len(raw)>2_000_000: raise ValueError("invalid source response")
        rows=json.loads(raw);prev=None
        lo,hi=[datetime.strptime(x,"%d/%m/%Y").date() for x in (first,last)]
        if not isinstance(rows,list) or not rows:raise ValueError("empty/non-list")
        for row in rows:
            d=datetime.strptime(row["data"],"%d/%m/%Y").date();v=float(row["valor"])
            if not lo<=d<=hi or d in values or (prev is not None and d<=prev) or not math.isfinite(v) or v<=0:
                raise ValueError("invalid/duplicate/unordered datum")
            if code==1 and d.weekday()>4:raise ValueError("FX weekend")
            values[d]=v;prev=d
        receipts.append({"code":code,"url":url,"status":status,"rows":len(rows),"sha256":hashlib.sha256(raw).hexdigest()})
    days=sorted(values);years=Counter(d.year for d in days)
    if any(years[y]<220 for y in range(2015,2026)) or max((b-a).days for a,b in zip(days,days[1:]))>7:raise ValueError("source coverage")
    return days,np.array([values[d] for d in days]),receipts

def contexts(dates):
    pd,pv,pr=acquire(432);fd,fv,fr=acquire(1);pol=[];fx=[]
    maxp=maxf=0
    for day in dates:
        d=date.fromisoformat(day);back=d-timedelta(days=90)
        i=bisect.bisect_left(pd,d)-1;k=bisect.bisect_left(pd,back)-1
        if k<0 or i<0 or (d-pd[i]).days>7 or (back-pd[k]).days>7:pol.append("unknown")
        else:
            delta=pv[i]-pv[k];pol.append("tightening" if delta>1e-9 else "easing" if delta< -1e-9 else "unchanged")
            maxp=max(maxp,(d-pd[i]).days,(back-pd[k]).days)
        j=bisect.bisect_left(fd,d)-1
        if j<20 or (d-fd[j]).days>7 or (fd[j]-fd[j-20]).days>40:fx.append("unknown")
        else:
            x=math.log(fv[j]/fv[j-20]);threshold=math.log(1.02)
            fx.append("depreciation" if x>threshold else "appreciation" if x< -threshold else "middle")
            maxf=max(maxf,(d-fd[j]).days)
    return {"policy":np.array(pol),"fx":np.array(fx)},pr+fr,{"policy_max_lag_days":maxp,"fx_max_lag_days":maxf}

def stats(mask):
    return {"dates":int(mask.sum()),"runs":cr.runs(mask)}

def pair_counts(a,b,part):
    out={k:stats(part&m) for k,m in {"both":a&b,"a_only":a&~b,"b_only":~a&b,"neither":~a&~b}.items()}
    out["screen"]=all(out[k]["dates"]>=20 and out[k]["runs"]>=10 for k in ("a_only","b_only"))
    return out

def main():
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    dates,st,ss=cr.windows();meta=json.loads((ROOT/"comparative-resonance"/"longitudinal-meta.json").read_text())["meta"]
    digest=hashlib.sha256(("\n".join(dates)+"\n").encode()).hexdigest()
    if digest!=meta["date_hash"] or len(dates)!=2483:raise ValueError("reference calendar changed")
    retained=json.loads((ROOT/"comparative-resonance"/"longitudinal-results.json").read_text())
    # Context data do not enter the astronomy calculations.
    ctx,acq,lags=contexts(dates)
    parts={"2016_2022":np.array([d<"2023-01-01" for d in dates]),"2023_2025":np.array([d>="2023-01-01" for d in dates])}
    masks={};summaries={};marginal_checks=0
    for key,d in (cr.CORE|cr.ALTERNATIVES).items():
        t,s=old.sample(d);edges=cr.stable_natal(old.chart(d,t,s))
        western,vedic=cr.contacts(t,s,st,ss);masks[key]={};summaries[key]={}
        for g,contacts in [("support",western["support"]),("vedic",vedic)]:
            result,m=cr.edge_masks(contacts,contacts,edges[g],dates)
            for k in ["Moon","Jupiter","Saturn","distributed_only"]:
                expected=retained[key][g]["individual"][k] if k!="distributed_only" else retained[key][g][k]
                actual=result["individual"][k] if k!="distributed_only" else result[k]
                if expected!=actual:raise ValueError(f"marginal drift: {key}/{g}/{k}")
                marginal_checks+=1
            same_edge=np.zeros(len(dates),bool)
            for a,b in edges[g]:
                whole=[c[:,a]&c[:,b] for c in contacts]
                same_edge|=whole[0]&(whole[1]|whole[2])
            slow=m["Jupiter"]|m["Saturn"]
            if np.any(same_edge&~(m["Moon"]&slow)):raise ValueError("invalid nesting")
            f={"Moon":m["Moon"],"distributed_only":m["distributed_only"],"slow":slow,"same_edge_fast_slow":same_edge,"Moon_without_same_edge_overlay":m["Moon"]&~same_edge}
            masks[key][g]=f
            summaries[key][g]={"eligible_edges":len(edges[g]),"all":{k:stats(v) for k,v in f.items()},"moon_and_any_slow":stats(m["Moon"]&slow)}
    # Retain every preselected contrast, mode, period, and context category.
    pairs=[*cr.PAIRS,("BBAS3","BBAS3_declared"),("PETR4","PETR4_declared"),("ITUB4","ITUB4_association")]
    context_labels={"policy":["tightening","easing","unchanged","unknown"],"fx":["depreciation","appreciation","middle","unknown"]}
    result={};context_counts={}
    for window,part in parts.items():
        context_counts[window]={axis:{label:stats(part&(ctx[axis]==label)) for label in labels} for axis,labels in context_labels.items()}
    for a,b in pairs:
        by={}
        for g in masks[a]:
            for kind in masks[a][g]:
                p={}
                for window,part in parts.items():
                    q={"unconditioned":pair_counts(masks[a][g][kind],masks[b][g][kind],part)}
                    for axis,labels in context_labels.items():
                        for label in labels:
                            q[axis+":"+label]=pair_counts(masks[a][g][kind],masks[b][g][kind],part&(ctx[axis]==label))
                    p[window]=q
                by[g+":"+kind]=p
        result[a+":"+b]=by
    receipt={"date_hash":digest,"dates":len(dates),"reference":"21:00 UTC on BVMF dates, not close","marginal_checks":marginal_checks,"acquisition":acq,"lags":lags,
             "context_counts":context_counts,"issuer_exposures":summaries,"contrasts":result,"financial_outcomes_inspected":False,"status":"geometric feasibility, not stock-model evidence"}
    print("CONTEXT_RESULT "+json.dumps(receipt,separators=(",",":"),allow_nan=False),flush=True)

if __name__=="__main__":main()
