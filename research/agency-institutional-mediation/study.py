"""Descriptive Copom decision/expectation mediation inquiry. No fit or psychological inference."""
import bisect
import hashlib
import itertools
import json
import math
import sys
import time
from collections import Counter
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from xml.etree import ElementTree as ET
import numpy as np
import swisseph as swe

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"contextual-hypotheses"))
from screen import acquire,old
URL="https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoSelic"
FIELDS=("Indicador","Data","Reuniao","Mediana","DesvioPadrao","numeroRespondentes","baseCalculo")
START=date(2019,1,1);END=date(2025,12,31)
LEDGER=json.loads((HERE/"meetings.json").read_text())
MEETINGS=LEDGER["meetings"]
VOTES={256:{"majority":5,"minority":4,"majority_change_pp":-.5,"minority_change_pp":-.25,
            "minutes":"https://www.bcb.gov.br/publicacoes/atascopom/02082023","minutes_date":"2023-08-08"},
       262:{"majority":5,"minority":4,"majority_change_pp":-.25,"minority_change_pp":-.5,
            "minutes":"https://www.bcb.gov.br/publicacoes/atascopom/08052024","minutes_date":"2024-05-14"}}

def emit(key,x): print(key+" "+json.dumps(x,sort_keys=True,allow_nan=False),flush=True)
def get(url,accept="application/json",limit=3_000_000):
    for i in range(3):
        try:
            with urlopen(Request(url,headers={"Accept":accept,"User-Agent":"AstrofinancialSensemakingResearch/0.5"}),timeout=45) as r:
                raw=r.read(limit+1);status=r.status
            if status!=200 or len(raw)>limit:raise ValueError("Source response status or size")
            return raw,{"url":url,"status":status,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
        except HTTPError as e:
            if e.code not in (502,503,504) or i==2:
                raise ValueError(f"HTTP {e.code} for {url}: {e.read(800).decode(errors='replace')}") from e
            time.sleep(2*(i+1))

def schema():
    url=URL.rsplit("/",1)[0]+"/$metadata";raw,rec=get(url,"application/xml")
    root=ET.fromstring(raw);local=lambda x:x.tag.rsplit("}",1)[-1]
    sets=[x for x in root.iter() if local(x)=="EntitySet" and x.get("Name")==URL.rsplit("/",1)[-1]]
    if len(sets)!=1:raise ValueError("Missing unique entity set")
    name=sets[0].get("EntityType").rsplit(".",1)[-1]
    types=[x for x in root.iter() if local(x)=="EntityType" and x.get("Name")==name]
    if len(types)!=1:raise ValueError("Missing unique entity type")
    fs={x.get("Name"):x.get("Type") for x in types[0] if local(x)=="Property"}
    if not set(FIELDS)<=fs.keys() or any(fs[k]!="Edm.String" for k in ("Indicador","Data","Reuniao")) or fs["baseCalculo"]!="Edm.Int32":
        raise ValueError("Unexpected schema: "+str(fs))
    rec["fields"]={k:fs[k] for k in FIELDS};emit("SELIC_SCHEMA",rec)
    return rec

def expectations():
    rec=schema();data={};receipts=[]
    for year in range(2019,2026):
        labels=[f"R{i}/{year}" for i in range(1,9)]+[f"R1/{year+1}"]
        lo=date(year,1,1);hi=date(year,12,31)
        selection=" or ".join(f"(Reuniao eq '{label}')" for label in labels)
        query={"$filter":f"(Indicador eq 'Selic') and (baseCalculo eq 0) and (Data ge '{lo}') and (Data le '{hi}') and ({selection})",
               "$select":",".join(FIELDS),"$orderby":"Data asc,Reuniao asc","$top":5000,"$format":"json"}
        raw,sr=get(URL+"?"+urlencode(query,quote_via=quote))
        obj=json.loads(raw)
        if any(k in obj for k in ("@odata.nextLink","odata.nextLink")):raise ValueError("Unexpected pagination")
        rows=obj.get("value")
        if not isinstance(rows,list) or len(rows)>=5000:raise ValueError("Invalid or capped Focus response")
        for row in rows:
            if not set(FIELDS)<=row.keys():raise ValueError("Missing fields")
            d=date.fromisoformat(row["Data"][:10]);label=row["Reuniao"]
            if row["Indicador"]!="Selic" or row["baseCalculo"]!=0 or label not in labels or not lo<=d<=hi or d.weekday()>4 or (d,label) in data:
                raise ValueError("Invalid/duplicate meeting-specific forecast key")
            v=float(row["Mediana"]);s=float(row["DesvioPadrao"]);n=row["numeroRespondentes"]
            if not math.isfinite(v) or not math.isfinite(s) or s<0 or type(n) is not int or n<2:
                raise ValueError("Invalid forecast statistics")
            data[d,label]=(v,s,n)
        sr["rows"]=len(rows);sr["year"]=year;sr["label_counts"]=dict(Counter(x["Reuniao"] for x in rows));receipts.append(sr)
        emit("SELIC_YEAR",{"year":year,"rows":len(rows),"label_counts":sr["label_counts"],"sha256":sr["sha256"]})
    return data,rec,receipts

def retry_macro(code):
    for i in range(3):
        try:return acquire(code)
        except HTTPError as e:
            if e.code not in (502,503,504) or i==2:raise
            time.sleep(2*(i+1))

def qualify_policy():
    pd,pv,pr=retry_macro(432);fd,fv,fr=retry_macro(1)
    prior=json.loads((ROOT/"human-mediated"/"aggregate-result.json").read_text())
    if [x["sha256"] for x in pr+fr]!=[x["sha256"] for x in prior["macro_receipts"]]:
        raise ValueError("Prior macro response hash mismatch")
    pol=dict(zip(pd,map(float,pv)));fx=dict(zip(fd,map(float,fv)))
    if [x["number"] for x in MEETINGS]!=list(range(220,276)):raise ValueError("Wrong meeting sequence")
    if Counter(date.fromisoformat(x["decision_date"]).year for x in MEETINGS)!={y:8 for y in range(2019,2026)}:
        raise ValueError("Wrong annual meeting counts")
    last=LEDGER["prior_target_pct"];changes={};effective_differences=[];dates=[]
    for x in MEETINGS:
        d=date.fromisoformat(x["decision_date"]);e=date.fromisoformat(x["effective_date"]);v=x["target_pct"]
        if d.weekday()!=2 or d not in fx or not 1<=(e-d).days<=3 or (dates and d<=dates[-1]):
            raise ValueError(f"Meeting date qualification {x}")
        if abs(pol[d]-last)>1e-9 or abs(pol[e]-v)>1e-9:
            raise ValueError(f"Rate ledger/SGS mismatch {x}; {pol[d]} {pol[e]} prior {last}")
        if v!=last:
            # SGS 432 is a daily target series; holiday calendar representation is
            # not necessarily the official first effective business day.
            candidates=[t for t in (d+timedelta(days=1),e) if abs(pol[t]-v)<=1e-9]
            if not candidates:raise ValueError("No qualified daily series target transition")
            encoded=min(candidates)
            changes[encoded]=v
            if encoded!=e:effective_differences.append({"number":x["number"],"decision_date":str(d),"sgs_transition_date":str(encoded),"official_effective_date":str(e),"rate":v})
        last=v;dates.append(d)
    observed={d:pol[d] for a,d in zip(pd,pd[1:]) if START<=d<=END and pol[a]!=pol[d]}
    if observed!=changes:raise ValueError(f"Transition set mismatch {sorted(set(observed)^set(changes))}")
    return fd,fx,pr+fr,{"meetings":len(MEETINGS),"target_transitions":len(changes),"exact_prior_hashes":4,"complete_transition_match":True,"encoded_transition_effective_date_differences":effective_differences}

def symbol(d):
    if swe.version!="2.10.03" or np.__version__!="2.3.5":raise ValueError("Unexpected versions")
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    times=[datetime.fromisoformat(d+"T"+t).replace(tzinfo=timezone.utc) for t in ("20:30:00","21:30:00","22:30:00")]
    t=np.array([old.positions(x,range(7)) for x in times]);s=np.array([old.positions(x,range(7),True) for x in times])
    def frame(a):
        return {old.BODIES[i]:{"longitude_deg":round(float(a[1,i]),6),"sampled_signs":[old.SIGNS[k] for k in sorted(set(map(int,old.sign(a[:,i]))))]} for i in range(7)}
    aspects=[]
    for i,j in itertools.combinations(range(7),2):
        sep=old.angular(t[:,i],t[:,j])
        for name,deg in old.MAJOR.items():
            err=np.abs(sep-deg)
            if err[1]<=3:
                aspects.append({"bodies":[old.BODIES[i],old.BODIES[j]],"aspect":name,"central_orb":round(float(err[1]),6),"sampled_orb_range":[round(float(err.min()),6),round(float(err.max()),6)],"stable":bool((err<=3).all())})
    return {"date":d,"reference_instants_utc":[x.isoformat() for x in times],"tropical":frame(t),
            "western_major_aspects":aspects,"western_traditional_lord_paths":old.vedic(t)["sign_lord_paths"],
            "lahiri":frame(s),"vedic":old.vedic(s),
            "tithi":[int(((row[1]-row[0])%360)//12)+1 for row in s]}

def diff(a,b,k=0):return None if a is None or b is None else float(a[k]-b[k])
def sign(x):return 1 if x>1e-8 else -1 if x< -1e-8 else 0
def avg(values):return float(np.mean(values)) if values else None
def summary(rows):
    out={}
    for category in ("all","above","exact","below","missing"):
        group=[r for r in rows if category=="all" or r["discrepancy_category"]==category]
        d=[r["current_median_discrepancy_pp"] for r in group if r["current_median_discrepancy_pp"] is not None]
        a1=[r["next_median_revision_a1_pp"] for r in group if r["next_median_revision_a1_pp"] is not None]
        a5=[r["next_median_revision_a5_pp"] for r in group if r["next_median_revision_a5_pp"] is not None]
        fx=[r["fx_log_change_pct"] for r in group if r["fx_log_change_pct"] is not None]
        paired=[r for r in group if r["current_median_discrepancy_pp"] is not None and sign(r["current_median_discrepancy_pp"]) and r["next_median_revision_a1_pp"] is not None and sign(r["next_median_revision_a1_pp"])]
        out[category]={"meetings":len(group),"decisions":dict(Counter(r["decision_direction"] for r in group)),
                       "discrepancy_n":len(d),"median_absolute_discrepancy_pp":float(np.median(np.abs(d))) if d else None,
                       "next_a1_n":len(a1),"mean_absolute_next_a1_pp":avg(list(map(abs,a1))),"mean_signed_next_a1_pp":avg(a1),
                       "next_a5_n":len(a5),"mean_absolute_next_a5_pp":avg(list(map(abs,a5))),"mean_signed_next_a5_pp":avg(a5),
                       "fx_n":len(fx),"mean_signed_fx_pct":avg(fx),"nonzero_discrepancy_next_a1_n":len(paired),
                       "same_sign_discrepancy_next_a1":sum(sign(r["current_median_discrepancy_pp"])==sign(r["next_median_revision_a1_pp"]) for r in paired)}
    return out

def main():
    fd,fx,macro,qualification=qualify_policy()
    emit("POLICY_QUALIFIED",qualification)
    sky={str(x["number"]):symbol(x["decision_date"]) for x in MEETINGS if x["number"] in VOTES}
    emit("POLICY_SYMBOLIC",sky)
    data,meta,receipts=expectations()
    rows=[];last=LEDGER["prior_target_pct"]
    for i,x in enumerate(MEETINGS):
        d=date.fromisoformat(x["decision_date"]);j=bisect.bisect_left(fd,d)
        p1,p5,a1,a5=fd[j-1],fd[j-5],fd[j+1],fd[j+5]
        if not START<=p5<p1<d<a1<a5<=END or max((d-p5).days,(a5-d).days)>12:raise ValueError("Reference window mismatch")
        next_label=(MEETINGS[i+1] if i+1<len(MEETINGS) else LEDGER["next_horizon"])["label"]
        cur=data.get((p1,x["label"]));cur5=data.get((p5,x["label"]));n0=data.get((p1,next_label));n1=data.get((a1,next_label));n5=data.get((a5,next_label))
        missing=[k for k,v in (("current_p1",cur),("current_p5",cur5),("next_p1",n0),("next_a1",n1),("next_a5",n5)) if v is None]
        rate=x["target_pct"];dis=rate-cur[0] if cur is not None else None
        row={**x,"prior_target_pct":last,"decision_change_pp":rate-last,"decision_direction":"hike" if rate>last else "cut" if rate<last else "hold",
             "reference_dates":{"p1":str(p1),"p5":str(p5),"a1":str(a1),"a5":str(a5)},"next_label":next_label,
             "prior_current_median_pct":cur[0] if cur else None,"prior_current_dispersion_pp":cur[1] if cur else None,
             "prior_current_respondents":cur[2] if cur else None,"current_pre_revision_pp":diff(cur,cur5),
             "current_median_discrepancy_pp":dis,"discrepancy_category":"missing" if dis is None else "above" if sign(dis)>0 else "below" if sign(dis)<0 else "exact",
             "next_prior_median_pct":n0[0] if n0 else None,"next_median_revision_a1_pp":diff(n1,n0),"next_median_revision_a5_pp":diff(n5,n0),
             "next_dispersion_change_a1_pp":diff(n1,n0,1),"next_dispersion_change_a5_pp":diff(n5,n0,1),
             "next_respondent_change_a1":diff(n1,n0,2),"next_respondent_change_a5":diff(n5,n0,2),
             "fx_log_change_pct":100*math.log(fx[a1]/fx[d]),"missing_fields":missing}
        if x["number"] in VOTES:row["documented_vote"]=VOTES[x["number"]]
        rows.append(row);last=rate
    result={"evidence_status":"descriptive decision and expectation relationships, not market surprise, causation or psychic measurement",
            "ledger_sha256":hashlib.sha256((HERE/"meetings.json").read_bytes()).hexdigest(),"protocol_sha256":hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest(),
            "runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "policy_qualification":qualification,"macro_receipts":macro,"focus_schema":meta,"focus_receipts":receipts,
            "forecast_rows":len(data),"missing_counts":dict(Counter(k for x in rows for k in x["missing_fields"])),"summary":summary(rows),
            "period_summaries":{str(y):summary([r for r in rows if r["decision_date"].startswith(str(y))]) for y in range(2019,2026)},
            "rows":rows,"symbolic":sky,"limits":["Fixed reference days, not verified publication times or vintages","Survey median discrepancy not market-implied surprise","Nonmatched populations, rolling composition, concurrent news and no causal identification","No individual psychology, equity prices, forecast fit or celestial influence claim"]}
    emit("AGENCY_RESULT",result)

if __name__=="__main__":main()
