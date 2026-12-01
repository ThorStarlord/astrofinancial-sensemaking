"""Frozen retrospective financial-transmission pilot; no astrological features."""
import bisect
import hashlib
import importlib.util
import json
import math
import re
import sys
import time
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import numpy as np
from astrofinancial.study import fit_predict

ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("focus_previous",ROOT/"human-mediated"/"study.py")
focus=importlib.util.module_from_spec(spec)
spec.loader.exec_module(focus)
CFTC="https://publicreporting.cftc.gov"
DATASET="gpe5-46if"
COHORTS=("dealer","asset_manager","leveraged_funds","other_reportable","nonreportable")
START=date(2019,1,1)
END=date(2025,12,31)
CUTOFF=date(2022,12,31)

def fetch(url,limit=3_000_000):
    try:
        with urlopen(Request(url,headers={"Accept":"application/json","User-Agent":"AstrofinancialSensemakingResearch/0.5"}),timeout=45) as r:
            raw=r.read(limit+1); status=r.status
    except HTTPError as e:
        raise ValueError(f"Source HTTP {e.code}: {url}; {e.read(800).decode(errors='replace')}") from e
    if status!=200 or len(raw)>limit: raise ValueError("Invalid or oversized source response")
    return json.loads(raw),{"url":url,"status":status,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def norm(x):
    return re.sub("[^a-z0-9]","",x.lower())

def cot():
    meta,receipt=fetch(f"{CFTC}/api/views/{DATASET}.json",8_000_000)
    names={norm(c["name"]):c["fieldName"] for c in meta["columns"] if "name" in c and "fieldName" in c}
    def field(*aliases):
        for a in aliases:
            if norm(a) in names:return names[norm(a)]
        raise ValueError(f"Missing CFTC field {aliases}; observed display names: {sorted(names)}")
    fields={"code":field("CFTC_Contract_Market_Code"),"date":field("Report_Date_as_YYYY_MM_DD"),
            "market":field("Market_and_Exchange_Names"),"oi":field("Open_Interest_All")}
    for cohort,prefixes in zip(COHORTS,[("Dealer",),("Asset_Mgr","Asset_Manager"),("Lev_Money","Leveraged_Money"),("Other_Rept","Other_Reportables"),("NonRept","Non_Rept","Nonreportable")]):
        for side in ("Long","Short"):
            fields[cohort+"_"+side.lower()]=field(*(f"{p}_Positions_{side}_All" for p in prefixes))
    query={"$select":",".join(dict.fromkeys(fields.values())),
           "$where":f"{fields['code']} = '102741' AND {fields['date']} >= '2019-01-01T00:00:00' AND {fields['date']} < '2026-01-01T00:00:00'",
           "$order":fields["date"]+" ASC","$limit":1000}
    rows,rec=fetch(f"{CFTC}/resource/{DATASET}.json?"+urlencode(query,quote_via=quote))
    print("CFTC_SCHEMA "+json.dumps(fields,sort_keys=True),flush=True)
    if not isinstance(rows,list) or not 315<=len(rows)<=378:raise ValueError(f"CFTC coverage count {len(rows)}")
    dates=[];net=[];interests=[];market_names=set();seen=set()
    def integer(v):
        if not re.fullmatch(r"\d+",str(v)):raise ValueError("Non-integer/nonnegative CFTC position")
        return int(v)
    for row in rows:
        d=date.fromisoformat(row[fields["date"]][:10])
        if row[fields["code"]]!="102741" or d.weekday()>4 or not START<=d<=END or (dates and d<=dates[-1]) or d.isocalendar()[:2] in seen:
            raise ValueError("CFTC date/code/weekly key qualification")
        seen.add(d.isocalendar()[:2]);dates.append(d)
        name=row[fields["market"]];market_names.add(name)
        if "BRAZILIAN REAL" not in name.upper() or "CHICAGO MERCANTILE EXCHANGE" not in name.upper():raise ValueError("CFTC market mismatch")
        oi=integer(row[fields["oi"]])
        if oi<=0:raise ValueError("CFTC open interest not positive")
        n=[]
        for cohort in COHORTS:
            l=integer(row[fields[cohort+"_long"]]);s=integer(row[fields[cohort+"_short"]])
            if max(l,s)>oi:raise ValueError("CFTC count exceeds open interest")
            n.append(l-s)
        if sum(n)!=0:raise ValueError(f"CFTC net market-clearing identity fails on {d}")
        interests.append(oi);net.append([v/oi for v in n])
    years=Counter(d.year for d in dates)
    if any(not 45<=years[y]<=54 for y in range(2019,2026)):raise ValueError("Year coverage failure")
    return dates,np.array(net),np.array(interests),{"schema":receipt,"source":rec,"fields":fields,"market_names":sorted(market_names),"year_counts":dict(years),"net_identity_rows":len(dates),"gap_days":dict(Counter((b-a).days for a,b in zip(dates,dates[1:])))}

def retry_macro(code):
    for attempt in range(3):
        try:
            return focus.acquire(code)
        except HTTPError as e:
            if e.code not in (502,503,504) or attempt==2:raise
            print(f"Transient macro HTTP {e.code}; retry same SGS {code} request sequence",flush=True)
            time.sleep(2*(attempt+1))

def previous_data():
    prior=json.loads((ROOT/"human-mediated"/"aggregate-result.json").read_text())
    days,p,sr,_,_=focus.retrieve()
    if [r["sha256"] for r in sr]!=[r["sha256"] for r in prior["survey_receipts"]]:
        raise ValueError("Focus source revision differs from frozen prior study; stop before fitting")
    print("FOCUS_REPLAY "+json.dumps({"exact_prior_focus_hashes":len(sr),"dates":len(days)}),flush=True)
    pd,pv,pr=retry_macro(432);fd,fv,fr=retry_macro(1)
    if [r["sha256"] for r in pr+fr]!=[r["sha256"] for r in prior["macro_receipts"]]:
        raise ValueError("Macro source revision differs from frozen prior study; stop before fitting")
    if days!=[d for d in fd if START<=d<=END]:raise ValueError("Focus versus FX reference dates mismatch")
    return days,p,pd,pv,fd,fv,{"focus":sr,"macro":pr+fr,"exact_prior_focus_hashes":len(sr),"exact_prior_macro_hashes":len(pr+fr)}

def prior_idx(days,d):
    i=bisect.bisect_left(days,d)-1
    if i<0 or not 1<=(d-days[i]).days<=7:raise ValueError("Missing/stale prior date")
    return i

def macro(pd,pv,fd,fv,d):
    i=prior_idx(fd,d);j=prior_idx(pd,d);k=prior_idx(pd,d-timedelta(days=90))
    if i<20:raise ValueError("Insufficient FX history")
    return [math.log(fv[i]/fv[i-5]),math.log(fv[i]/fv[i-20]),pv[j],pv[j]-pv[k]]

def expectation(days,p,d):
    i=prior_idx(days,d)
    if i<5:raise ValueError("Insufficient Focus history")
    return list(p[i,:2]-p[i-5,:2])

def season(d):
    a=2*math.pi*(d.timetuple().tm_yday-1)/365.2425
    return [math.sin(a),math.cos(a)]

def monday(d):return d-timedelta(days=d.weekday())

def consecutive(a,b):return 5<=(b-a).days<=9 and (monday(b)-monday(a)).days==7

def interval(diff,block):
    rng=np.random.default_rng(7129);n=len(diff)
    starts=rng.integers(0,n,size=(4000,(n+block-1)//block))
    ix=((starts[:,:,None]+np.arange(block))%n).reshape(4000,-1)[:,:n]
    return np.quantile(diff[ix].mean(axis=1),[.00625,.99375]).tolist()

def compare(x,extra,y,targets,starts=None):
    x=np.asarray(x);extra=np.asarray(extra);y=np.asarray(y)
    if not np.isfinite(np.column_stack((x,extra,y))).all():raise ValueError("Nonfinite model inputs")
    tr=np.array([d<=CUTOFF for d in targets]);ho=np.array([d>CUTOFF for d in targets])
    if starts is not None:ho&=np.array([d>CUTOFF for d in starts])
    tr[np.flatnonzero(tr)[-2:]]=False
    if tr.sum()<140 or ho.sum()<100:raise ValueError(f"Insufficient train/later counts {tr.sum()}/{ho.sum()}")
    b=(y[ho]-fit_predict(x[tr],y[tr],x[ho]))**2
    z=np.column_stack((x,extra));a=(y[ho]-fit_predict(z[tr],y[tr],z[ho]))**2
    diff=b-a;rel=float(diff.mean()/b.mean()) if b.mean()>0 else None
    ci4=interval(diff,4);ci12=interval(diff,12)
    later_dates=[d for d,m in zip(targets,ho) if m];train_dates=[d for d,m in zip(targets,tr) if m]
    return {"training":int(tr.sum()),"later":int(ho.sum()),"purged_or_boundary":int((~(tr|ho)).sum()),
            "train_last":str(train_dates[-1]),"later_first":str(later_dates[0]),"later_last":str(later_dates[-1]),
            "later_gap_days":dict(Counter((b-a).days for a,b in zip(later_dates,later_dates[1:]))),
            "baseline_mse":float(b.mean()),"augmented_mse":float(a.mean()),"relative_improvement":rel,
            "paired_loss_interval_98_75_block4":ci4,"paired_loss_interval_98_75_block12":ci12,
            "meets_screen":rel is not None and rel>=.05 and ci4[0]>0 and ci12[0]>0}

def descriptive(dates,net):
    out={}
    for label,select in [("2019_2022",lambda d:d<=CUTOFF),("2023_2025",lambda d:d>CUTOFF)]:
        i=[i for i in range(1,len(dates)) if select(dates[i]) and consecutive(dates[i-1],dates[i])]
        delta=net[i]-net[np.array(i)-1];levels=net[i]
        pairs={}
        for a,b in ((0,1),(0,2),(1,2)):
            pairs[COHORTS[a]+":"+COHORTS[b]]={"opposite_sign_changes":int((delta[:,a]*delta[:,b]<0).sum()),"same_sign_changes":int((delta[:,a]*delta[:,b]>0).sum()),"either_zero":int((delta[:,a]*delta[:,b]==0).sum()),"correlation":float(np.corrcoef(delta[:,a],delta[:,b])[0,1])}
        out[label]={"weeks":len(i),"mean_net_share":dict(zip(COHORTS,levels.mean(axis=0).tolist())),"mean_absolute_change":dict(zip(COHORTS,np.abs(delta).mean(axis=0).tolist())),
                    "signed_change_correlations":np.corrcoef(delta.T).tolist(),"pair_contrasts":pairs,
                    "mean_gross_redistribution_index":float((np.abs(delta).sum(axis=1)/2).mean())}
    return out

def main():
    if np.__version__!="2.3.5":raise ValueError("Pinned NumPy required")
    dates,net,oi,cot_receipt=cot()
    descriptive_result=descriptive(dates,net)
    print("CFTC_QUALIFIED "+json.dumps({"cot":cot_receipt,"dates":len(dates),"first":str(dates[0]),"last":str(dates[-1]),"descriptive":descriptive_result},sort_keys=True,allow_nan=False),flush=True)
    f,p,pd,pv,fd,fv,source=previous_data()
    first_exclusions=Counter();second_exclusions=Counter()
    x=[[] for _ in range(3)];e=[];y=[[] for _ in range(3)];targets=[]
    bx=[];be=[];by=[];bt=[];bs=[]
    bad=[(date(2019,1,1),date(2019,3,31)),(date(2023,1,31),date(2023,3,21)),(date(2025,9,30),END)]
    for i,d in enumerate(dates):
        if i<2 or not consecutive(dates[i-2],dates[i-1]) or not consecutive(dates[i-1],d):
            first_exclusions["nonconsecutive_or_insufficient_cot_history"]+=1
        elif dates[i-1]<=f[5]:
            first_exclusions["initial_focus_history"]+=1
        else:
            prev=dates[i-1];controls=macro(pd,pv,fd,fv,prev)+season(d)
            for c in range(3):
                x[c].append([net[i-1,c],net[i-1,c]-net[i-2,c],math.log(oi[i-1]),math.log(oi[i-1]/oi[i-2])]+controls)
                y[c].append(net[i,c]-net[i-1,c])
            e.append(expectation(f,p,prev));targets.append(d)
        if i<1 or not consecutive(dates[i-1],d):
            second_exclusions["nonconsecutive_or_insufficient_cot_history"]+=1;continue
        if any(lo<=d<=hi for lo,hi in bad):
            second_exclusions["known_reporting_disruption"]+=1;continue
        start=monday(d)+timedelta(days=14);end=start+timedelta(days=7)
        if end>END:
            second_exclusions["target_beyond_sample"]+=1;continue
        if start<=f[5]:
            second_exclusions["initial_focus_history"]+=1;continue
        a=prior_idx(fd,start);b=prior_idx(fd,end)
        if not 4<=(fd[b]-fd[a]).days<=10:raise ValueError("Weekly FX interval coverage failure")
        bx.append(macro(pd,pv,fd,fv,start)+expectation(f,p,start)+season(start))
        be.append(list(net[i,:3])+list(net[i,:3]-net[i-1,:3]))
        by.append(math.log(fv[b]/fv[a]));bt.append(end);bs.append(start)
    results={COHORTS[c]+"_expectations":compare(x[c],e,y[c],targets) for c in range(3)}
    results["fx_positions"]=compare(bx,be,by,bt,bs)
    out={"evidence_status":"retrospective exploratory conventional transmission, not causal mediation or astrology",
         "protocol_sha256":hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest(),"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         "cot":cot_receipt,"previous_sources":source,"cot_dates":len(dates),"first":str(dates[0]),"last":str(dates[-1]),"cohorts":COHORTS,
         "descriptive":descriptive_result,"stage_a_exclusions":dict(first_exclusions),"stage_b_exclusions":dict(second_exclusions),
         "stage_a_eligible":len(targets),"stage_b_eligible":len(bt),"results":results,
         "limits":["Aggregate positions and aggregate forecasts describe different populations","Net exposure changes are not trades or psychological measures","Reference-date retrospective data, no release-vintage verification","No astrological features, equity return model or causal inference"]}
    print("TRANSMISSION_RESULT "+json.dumps(out,sort_keys=True,allow_nan=False),flush=True)

if __name__=="__main__":main()
