"""Bounded descriptive information-update inquiry; no fit, raw data retention or psychology inference."""
import bisect, hashlib, json, math, re, time
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from statistics import mean
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
BASE="https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/"
ENDPOINT="ExpectativaMercadoMensais"
FIELDS=("Indicador","Data","DataReferencia","Mediana","DesvioPadrao","numeroRespondentes","baseCalculo")
RELEASES=[(f"2026-{i:02d}-01",d) for i,d in enumerate(
    ["2026-02-10","2026-03-12","2026-04-10","2026-05-12","2026-06-12",
     "2026-07-10","2026-08-11","2026-09-11","2026-10-09","2026-11-12"],1)]
def get(url,accept="application/json"):
    for n in range(3):
        try:
            with urlopen(Request(url,headers={"Accept":accept,"User-Agent":"AstrofinancialSensemakingResearch/0.5"}),timeout=40) as r:
                raw=r.read(3_000_001);status=r.status
            if status!=200 or len(raw)>3_000_000:raise ValueError("invalid source status or size")
            return raw,{"url":url,"status":status,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
        except HTTPError as exc:
            if exc.code not in (502,503,504) or n==2:raise ValueError(f"HTTP {exc.code}: {exc.read(400).decode(errors='replace')}") from exc
            time.sleep(2*(n+1))
def schema():
    raw,rec=get(BASE+"$metadata","application/xml")
    tree=ET.fromstring(raw);local=lambda x:x.tag.rsplit("}",1)[-1]
    sets=[x for x in tree.iter() if local(x)=="EntitySet" and x.get("Name")==ENDPOINT]
    if len(sets)!=1:raise ValueError("monthly entity set absent")
    name=sets[0].get("EntityType").rsplit(".",1)[-1]
    types=[x for x in tree.iter() if local(x)=="EntityType" and x.get("Name")==name]
    if len(types)!=1:raise ValueError("ambiguous type")
    fs={x.get("Name"):x.get("Type") for x in types[0] if local(x)=="Property"}
    if not set(FIELDS)<=fs.keys() or any(fs[k]!="Edm.String" for k in ("Indicador","Data","DataReferencia")) or fs["baseCalculo"]!="Edm.Int32":raise ValueError("unexpected schema: "+str(fs))
    rec["fields"]={k:fs[k] for k in FIELDS};return rec
def monthly():
    meta=schema();data={};recs=[]
    labels=[f"{i:02d}/2026" for i in range(1,13)]+["01/2027"]
    selection=" or ".join(f"(DataReferencia eq '{x}')" for x in labels)
    for lo,hi in [("2026-01-01","2026-03-31"),("2026-04-01","2026-06-30"),("2026-07-01","2026-09-30"),("2026-10-01","2026-11-30")]:
        query={"$filter":f"(Indicador eq 'IPCA') and (baseCalculo eq 0) and (Data ge '{lo}') and (Data le '{hi}') and ({selection})",
               "$select":",".join(FIELDS),"$orderby":"Data asc,DataReferencia asc","$top":5000,"$format":"json"}
        raw,rec=get(BASE+ENDPOINT+"?"+urlencode(query,quote_via=quote))
        obj=json.loads(raw)
        if any(k in obj for k in ("@odata.nextLink","odata.nextLink")):raise ValueError("unexpected pagination")
        rows=obj.get("value")
        if not isinstance(rows,list) or not rows or len(rows)>=5000:raise ValueError("missing or capped rows")
        unavailable=0
        for r in rows:
            if not set(FIELDS)<=r.keys():raise ValueError("missing source fields")
            d=date.fromisoformat(r["Data"][:10]);label=r["DataReferencia"];key=(d,label)
            if r["Indicador"]!="IPCA" or r["baseCalculo"]!=0 or label not in labels or not lo<=d.isoformat()<=hi or d.weekday()>4 or key in data:raise ValueError("invalid or duplicate forecast key")
            # Preserve unavailable values as unavailable, do not coerce a missing statistic to zero.
            v,s,n=r["Mediana"],r["DesvioPadrao"],r["numeroRespondentes"]
            if v is None or s is None or n is None or (type(n) is int and n<2):
                data[key]=None;unavailable+=1;continue
            v=float(v);s=float(s)
            if not math.isfinite(v) or not math.isfinite(s) or s<0 or type(n) is not int or n<2:raise ValueError("invalid stats")
            data[key]={"median":v,"sd":s,"n":n}
        rec.update({"rows":len(rows),"unavailable_rows":unavailable,"label_counts":dict(Counter(x["DataReferencia"] for x in rows))});recs.append(rec)
        print("ACQUIRED "+json.dumps({"range":[lo,hi],"rows":len(rows),"unavailable":unavailable,"sha256":rec["sha256"]}),flush=True)
    return data,meta,recs
def sgs(code,end):
    url=f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?"+urlencode({"formato":"json","dataInicial":"01/01/2026","dataFinal":end})
    raw,rec=get(url);data={};prev=None
    for r in json.loads(raw):
        d=datetime.strptime(r["data"],"%d/%m/%Y").date();v=float(r["valor"])
        if d.year!=2026 or d>datetime.strptime(end,"%d/%m/%Y").date() or (prev is not None and d<=prev) or not math.isfinite(v) or (code==1 and (v<=0 or d.weekday()>4)) or (code==433 and (d.day!=1 or v<=-100)):raise ValueError("invalid SGS row")
        data[d]=v;prev=d
    rec["rows"]=len(data);return data,rec
def target(month,delta):
    n=month.year*12+month.month-1+delta
    return f"{n%12+1:02d}/{n//12}"
def delta(a,b,key):
    return None if a is None or b is None else round(a[key]-b[key],8)
def sign(x):
    return "unavailable" if x is None else "+" if x>1e-8 else "-" if x< -1e-8 else "0"
def avg(xs):
    a=[x for x in xs if x is not None];return {"n":len(a),"mean":mean(a) if a else None}
def summ(rows):
    out={"events":len(rows)}
    for horizon in ("near","far"):
        out[horizon]={}
        for k in ("prior","a1","a5"):
            rs=[x[horizon][k] for x in rows]
            out[horizon][k]={"absolute_median_change_pp":avg([abs(x["median"]) if x["median"] is not None else None for x in rs]),
                "signed_sd_change_pp":avg([x["sd"] for x in rs]),"respondent_count_changes":dict(Counter(sign(x["n"]) for x in rs)),
                "median_direction":dict(Counter(sign(x["median"]) for x in rs)),
                "discrepancy:revision":dict(Counter(sign(x["survey_discrepancy_pp"])+":"+sign(x[horizon][k]["median"]) for x in rows))}
    out["fx_b1_a1_log_pct"]=avg([x["fx_log_pct"]["a1"] for x in rows]);out["fx_b1_a5_log_pct"]=avg([x["fx_log_pct"]["a5"] for x in rows])
    return out
def main():
    forecasts,metadata,recs=monthly();actual,ar=sgs(433,"31/10/2026");fx,fr=sgs(1,"30/11/2026");days=sorted(fx)
    if sorted(actual)!=[date(2026,m,1) for m in range(1,11)] or abs(actual[date(2026,9,1)]-.82)>1e-8 or abs(actual[date(2026,10,1)]-.14)>1e-8:raise ValueError("IPCA coverage or external headline check mismatch")
    if len(days)<200 or max((b-a).days for a,b in zip(days,days[1:]))>7:raise ValueError("FX coverage")
    rows=[]
    for m,d in RELEASES:
        month=date.fromisoformat(m);release=date.fromisoformat(d)
        i=bisect.bisect_left(days,release);j=bisect.bisect_right(days,release)
        if i<5 or j+4>=len(days):raise ValueError("reference window unavailable")
        ds={"b5":days[i-5],"b1":days[i-1],"a1":days[j],"a5":days[j+4]}
        if (release-ds["b1"]).days>7 or (ds["a1"]-release).days>7:raise ValueError("reference date gap")
        prior=forecasts.get((ds["b1"],target(month,0)))
        row={"reference_month":m[:7],"release_date":d,"correction_related":month.month in (7,8),
             "reference_dates":{k:str(v) for k,v in ds.items()},"actual_ipca_final_vintage_pct":actual[month],
             "prior_same_month":prior,"survey_discrepancy_pp":None if prior is None else round(actual[month]-prior["median"],8),
             "fx_log_pct":{k:100*math.log(fx[ds[k]]/fx[ds["b1"]]) for k in ("a1","a5")}}
        for horizon,offset in [("near",0),("far",2)]:
            label=target(release,offset);v={k:forecasts.get((dt,label)) for k,dt in ds.items()}
            row[horizon]={"target":label,"snapshots":v}
            for key,a,b in [("prior","b1","b5"),("a1","a1","b1"),("a5","a5","b1")]:
                row[horizon][key]={f:delta(v[a],v[b],f) for f in ("median","sd","n")}
        rows.append(row)
    receipt={"status":"descriptive public information-event observations; not causal or astrology test","protocol_sha256":hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest(),
             "script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),"schema":metadata,"focus":recs,"ipca":ar,"fx":fr,"events":rows,
             "summary":summ(rows),"correction_excluded":summ([r for r in rows if not r["correction_related"]]),
             "limits":["Final historical actual values, not authenticated as-released vintages","Reference dates not respondent or release timestamps","No participant linkage, interaction measures, actual action or causal identification"]}
    print("INFORMATION_RESULT "+json.dumps(receipt,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
