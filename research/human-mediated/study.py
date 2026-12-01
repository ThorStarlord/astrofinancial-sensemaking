"""Frozen Focus aggregate-expectation research. No individual psychological inference."""
import bisect
import hashlib
import json
import math
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from xml.etree import ElementTree as ET

import numpy as np
import swisseph as swe

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"contextual-hypotheses"))
from screen import acquire
from astrofinancial.study import fit_predict

URL="https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoInflacao12Meses"
FIELDS=("Indicador","Data","Suavizada","baseCalculo","Mediana","DesvioPadrao","numeroRespondentes")
CUTOFF=date(2022,12,31)

def source_schema():
    url=URL.rsplit("/",1)[0]+"/$metadata"
    with urlopen(Request(url,headers={"Accept":"application/xml","User-Agent":"AstrofinancialSensemakingResearch/0.5"}),timeout=30) as resp:
        raw=resp.read(3_000_001)
    if len(raw)>3_000_000:raise ValueError("Metadata response too large")
    root=ET.fromstring(raw)
    local=lambda x:x.tag.rsplit("}",1)[-1]
    matches=[e for e in root.iter() if local(e)=="EntitySet" and e.get("Name")==URL.rsplit("/",1)[-1]]
    if len(matches)!=1:raise ValueError("Entity set not uniquely documented")
    name=matches[0].get("EntityType").rsplit(".",1)[-1]
    types=[e for e in root.iter() if local(e)=="EntityType" and e.get("Name")==name]
    if len(types)!=1:raise ValueError("Entity type not uniquely documented")
    fields={e.get("Name"):e.get("Type") for e in types[0] if local(e)=="Property"}
    if not set(FIELDS)<=fields.keys():raise ValueError("Source schema lacks required fields")
    print("FOCUS_SCHEMA "+json.dumps({k:fields[k] for k in FIELDS}),flush=True)
    smooth=fields["Suavizada"]
    if smooth=="Edm.String":literal="'S'";value="S"
    elif smooth=="Edm.Boolean":literal="true";value=True
    else:raise ValueError("Unrecognized smoothed selection schema")
    if fields["Data"]=="Edm.String":
        date_literal=lambda d:f"'{d}'"
    elif fields["Data"]=="Edm.Date":
        date_literal=lambda d:str(d)
    else:raise ValueError("Unrecognized reference date schema")
    return literal,value,date_literal,{"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"fields":{k:fields[k] for k in FIELDS}}

def retrieve():
    literal,smooth,date_literal,schema=source_schema()
    data={}; receipts=[]
    for year in range(2019,2026):
        lo=date(year,1,1);hi=date(year,12,31)
        url=URL+"?"+urlencode({"$filter":f"(Indicador eq 'IPCA') and (Suavizada eq {literal}) and (baseCalculo eq 0) and (Data ge {date_literal(lo)}) and (Data le {date_literal(hi)})",
                               "$select":",".join(FIELDS),"$orderby":"Data asc","$top":1000,"$format":"json"},quote_via=quote)
        try:
            with urlopen(Request(url,headers={"Accept":"application/json","User-Agent":"AstrofinancialSensemakingResearch/0.5"}),timeout=45) as resp:
                raw=resp.read(2_000_001);status=resp.status
        except HTTPError as e:
            # Retain only an error response, never survey observations.
            body=e.read(1500).decode("utf-8",errors="replace")
            raise ValueError(f"Focus request {year} failed HTTP {e.code}: {body}") from e
        if status!=200 or len(raw)>2_000_000:raise ValueError("Invalid source response")
        obj=json.loads(raw)
        if any(k in obj for k in ("@odata.nextLink","odata.nextLink")):raise ValueError("Unexpected pagination")
        rows=obj.get("value")
        if not isinstance(rows,list) or not 220<=len(rows)<=366:raise ValueError(f"Unexpected coverage in {year}: {len(rows) if isinstance(rows,list) else 'not a list'}")
        prev=None
        for row in rows:
            if not set(FIELDS)<=row.keys():raise ValueError("Missing required fields")
            if row["Indicador"]!="IPCA" or row["Suavizada"]!=smooth or row["baseCalculo"]!=0:raise ValueError("Selection mismatch")
            d=date.fromisoformat(row["Data"][:10])
            m=float(row["Mediana"]);s=float(row["DesvioPadrao"]);n=row["numeroRespondentes"]
            if not lo<=d<=hi or d.weekday()>4 or d in data or (prev is not None and d<=prev):raise ValueError("Invalid reference date")
            if not math.isfinite(m) or not math.isfinite(s) or s<0 or type(n) is not int or n<2:raise ValueError("Invalid aggregate fields")
            data[d]=(m,s,n);prev=d
        receipts.append({"url":url,"status":status,"rows":len(rows),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()})
    dates=sorted(data);gaps=Counter((b-a).days for a,b in zip(dates,dates[1:]))
    if max(gaps)>7:raise ValueError("Reference date gap exceeds seven days")
    return dates,np.asarray([data[d] for d in dates],dtype=float),receipts,dict(gaps),schema

def macro(dates):
    pd,pv,pr=acquire(432);fd,fv,fr=acquire(1)
    result=[];maxlags=[0,0,0]
    for d in dates:
        back=d-timedelta(days=90)
        i=bisect.bisect_left(pd,d)-1;k=bisect.bisect_left(pd,back)-1;j=bisect.bisect_left(fd,d)-1
        if i<0 or k<0 or j<20:raise ValueError("Insufficient macro history")
        lags=[(d-pd[i]).days,(back-pd[k]).days,(d-fd[j]).days]
        if min(lags)<1 or max(lags)>7 or (fd[j]-fd[j-20]).days>40:raise ValueError("Macro staleness")
        maxlags=[max(a,b) for a,b in zip(maxlags,lags)]
        result.append([pv[i],pv[i]-pv[k],math.log(fv[j]/fv[j-20])])
    fx={d for d in fd if date(2019,1,1)<=d<=date(2025,12,31)}
    survey=set(dates)
    return np.array(result),pr+fr,{"max_lag_days":maxlags,"focus_only":len(survey-fx),"fx_only":len(fx-survey),"shared":len(survey&fx)}

def astronomy(dates):
    if swe.version!="2.10.03" or np.__version__!="2.3.5":raise ValueError("Unexpected dependency versions")
    swe.set_sid_mode(swe.SIDM_LAHIRI);result=[]
    for d in dates:
        jd=swe.julday(d.year,d.month,d.day,15.,swe.GREG_CAL);values=[]
        for b,sid in ((swe.SUN,False),(swe.MOON,False),(swe.MOON,True)):
            p,flags=swe.calc_ut(jd,b,swe.FLG_MOSEPH|(swe.FLG_SIDEREAL if sid else 0))
            if not flags&swe.FLG_MOSEPH or bool(flags&swe.FLG_SIDEREAL)!=sid or not math.isfinite(p[0]) or not 0<=p[0]<360:raise ValueError("Astronomy flag/coordinate mismatch")
            values.append(p[0])
        result.append(values)
    return np.asarray(result)

def interval(diff,block):
    n=len(diff);rng=np.random.default_rng(7129)
    starts=rng.integers(0,n,size=(4000,(n+block-1)//block))
    ix=((starts[:,:,None]+np.arange(block))%n).reshape(4000,-1)[:,:n]
    return np.quantile(diff[ix].mean(axis=1),[.00625,.99375]).tolist()

def compare(x,extra,y,tr,ho):
    base=np.maximum(0,fit_predict(x[tr],y[tr],x[ho]))
    aug=np.column_stack((x,extra))
    pred=np.maximum(0,fit_predict(aug[tr],y[tr],aug[ho]))
    a=(y[ho]-base)**2;b=(y[ho]-pred)**2;diff=a-b
    m=extra[ho].astype(bool)
    if min(m.sum(),(~m).sum())<20:raise ValueError("Insufficient exclusive exposure")
    rel=float(diff.mean()/a.mean()) if a.mean()>0 else None
    ci20=interval(diff,20);ci60=interval(diff,60)
    return {"baseline_mse":float(a.mean()),"augmented_mse":float(b.mean()),"relative_improvement":rel,
            "paired_loss_difference_interval_98_75_block20":ci20,"paired_loss_difference_interval_98_75_block60":ci60,
            "meets_screen":rel is not None and rel>=.05 and ci20[0]>0 and ci60[0]>0,
            "fixed_n":int(m.sum()),"other_n":int((~m).sum()),"fixed_mean_abs_change_pp":float(y[ho][m].mean()),
            "other_mean_abs_change_pp":float(y[ho][~m].mean())}

def main():
    dates,p,receipts,gaps,schema=retrieve();mac,mr,coverage=macro(dates);sky=astronomy(dates)
    delta=np.diff(p[:,:2],axis=0,prepend=np.full((1,2),np.nan));i=np.arange(20,len(dates)-1);j=i+1
    tr=np.array([dates[k]<=CUTOFF for k in j]);ho=np.array([dates[k]>CUTOFF for k in j]);tr[np.flatnonzero(tr)[-5:]]=False
    if tr.sum()<500 or ho.sum()<500:raise ValueError("Insufficient partition sizes")
    phase=(sky[j,1]-sky[j,0])%360;rad=np.deg2rad(phase);tithi=(phase//12).astype(int)
    seasonal=np.array([2*math.pi*(dates[k].timetuple().tm_yday-1)/365.2425 for k in j])
    base=np.column_stack([p[i,:2],np.log(p[i,2]),delta[i],
        np.array([np.abs(delta[k-19:k+1]).mean(axis=0) for k in i]),
        p[i,:2]-p[i-5,:2],*[np.array([float(dates[k].weekday()==w) for k in j]) for w in range(4)],
        np.sin(seasonal),np.cos(seasonal),[(dates[k]-dates[k-1]).days for k in j],
        mac[i],np.sin(rad),np.cos(rad),*[(tithi==k).astype(float) for k in range(29)]])
    if not np.isfinite(base).all():raise ValueError("Nonfinite features")
    out={}
    for col,name in enumerate(("absolute_median_revision","absolute_dispersion_change")):
        y=np.abs(delta[j,col]);out[name]={}
        for frame,sc in (("tropical",1),("lahiri",2)):
            fixed=((sky[j,sc]//30).astype(int)%3==1).astype(float)
            out[name][frame]=compare(base,fixed,y,tr,ho)
    record={"evidence_status":"exploratory aggregate expectation association; not individual psychology or financial mediation",
            "source":"BCB Focus 12-month smoothed IPCA, baseCalculo=0, ODbL",
            "protocol_sha256":hashlib.sha256(Path(__file__).with_name("PROTOCOL.md").read_bytes()).hexdigest(),
            "runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "schema":schema,"survey_receipts":receipts,"macro_receipts":mr,"date_coverage_comparison":coverage,
            "observations":len(dates),"first":str(dates[0]),"last":str(dates[-1]),"year_counts":dict(Counter(d.year for d in dates)),"gap_days":gaps,
            "training":int(tr.sum()),"purge":int((~(tr|ho)).sum()),"later":int(ho.sum()),
            "training_last_target":str(dates[j[tr][-1]]),"later_first_target":str(dates[j[ho][0]]),"later_last_target":str(dates[j[ho][-1]]),
            "reference":"15:00 UTC, not actual survey submission/publication time",
            "engines":{"swiss":swe.version,"numpy":np.__version__},"results":out,
            "limits":["Rolling aggregate forecasts, not a fixed cohort or psychometric measure","No individual natal or belief data; no stock prices","Date-level retrospective features, not historical release-vintage verification","No causal mediation or predictive financial claim"]}
    print("FOCUS_RESULT "+json.dumps(record,sort_keys=True,allow_nan=False),flush=True)

if __name__=="__main__":main()
