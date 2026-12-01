"""Comparative survey discrepancies and fixed-target updating; not a market-surprise estimator."""
import bisect,hashlib,json,math,time,statistics as st
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date,datetime,timedelta
from pathlib import Path
from urllib.parse import urlencode,quote
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from xml.etree import ElementTree as ET
import exchange_calendars as xc
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
URL="https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoSelic"
FIELDS=("Indicador","Data","Reuniao","Mediana","DesvioPadrao","numeroRespondentes","baseCalculo")
LEDGER=json.loads((HERE/"meetings.json").read_text())
PRIOR=json.loads((ROOT/"agency-institutional-mediation/aggregate-result.json").read_text())
MEETINGS=LEDGER["meetings"]
def emit(k,x): print(k+" "+json.dumps(x,sort_keys=True,allow_nan=False),flush=True)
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


def focus_job(job):
    y,b,extra=job
    labels=["R2/2025"] if extra else [f"R{i}/{y}" for i in range(1,9)]+[f"R1/{y+1}"]
    lo=date(y,12,1) if extra else date(y,1,1)
    hi=date(y,11,30) if y==2026 else date(y,12,31)
    if y<2026 and not extra:
        old=PRIOR["focus_receipts"][y-2019]
        u=old["url"].replace("baseCalculo%20eq%200%29",f"baseCalculo%20eq%20{b}%29")
    else:
        sel=" or ".join(f"(Reuniao eq '{v}')" for v in labels)
        q={"$filter":f"(Indicador eq 'Selic') and (baseCalculo eq {b}) and (Data ge '{lo}') and (Data le '{hi}') and ({sel})","$select":",".join(FIELDS),"$orderby":"Data asc,Reuniao asc","$top":5000,"$format":"json"}
        u=URL+"?"+urlencode(q,quote_via=quote)
    raw,rec=get(u);obj=json.loads(raw)
    rr=obj["value"]
    if not isinstance(rr,list) or len(rr)>=5000 or any(k.endswith("nextLink") for k in obj):raise ValueError("Pagination or cap")
    data={};bad=0
    for a in rr:
        d=date.fromisoformat(a["Data"]);label=a["Reuniao"];key=(b,d,label)
        if a["Indicador"]!="Selic" or a["baseCalculo"]!=b or label not in labels or not lo<=d<=hi or d.weekday()>4 or key in data:raise ValueError("Invalid focus key")
        v,s,n=a["Mediana"],a["DesvioPadrao"],a["numeroRespondentes"]
        if v is None or s is None or n is None or (type(n) is int and n<2):
            data[key]=None;bad+=1;continue
        if type(n) is not int or not math.isfinite(float(v)) or not math.isfinite(float(s)) or float(s)<0:raise ValueError("Bad stats")
        data[key]=(float(v),float(s),n)
    rec.update(year=y,base=b,extra=extra,rows=len(rr),unavailable=bad,label_counts=dict(Counter(x["Reuniao"] for x in rr)))
    if b==0 and y<2026 and not extra:rec["prior_sha_match"]=rec["sha256"]==old["sha256"]
    emit("FOCUS_SOURCE",rec)
    return data,rec
def focus():
    meta=schema();jobs=[(y,b,False) for y in range(2019,2027) for b in (0,1)]+[(2024,b,True) for b in (0,1)]
    data={};receipts=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for rows,rec in pool.map(focus_job,jobs):
            if data.keys()&rows.keys():raise ValueError("Duplicate across requests")
            data.update(rows);receipts.append(rec)
    return data,meta,receipts
def macro():
    jobs=[(x["code"],x["url"],x["sha256"]) for x in PRIOR["macro_receipts"]]
    jobs += [(k,f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{k}/dados?"+urlencode({"formato":"json","dataInicial":"01/01/2026","dataFinal":"30/11/2026"}),None) for k in (1,432)]
    out={1:{},432:{}};recs=[]
    for k,u,expected in jobs:
        raw,rec=get(u);rows=json.loads(raw)
        if expected and expected!=rec["sha256"]:raise ValueError("Old macro source changed")
        for a in rows:
            d=datetime.strptime(a["data"],"%d/%m/%Y").date();v=float(a["valor"])
            if d in out[k] or not math.isfinite(v) or v<=0:raise ValueError("Invalid macro row")
            out[k][d]=v
        rec.update(code=k,rows=len(rows),prior_sha_match=expected==rec["sha256"] if expected else None);recs.append(rec)
    prior=LEDGER["prior_target_pct"];pol=out[432];mismatch=[]
    for m in MEETINGS:
        d=date.fromisoformat(m["decision_date"]);e=date.fromisoformat(m["effective_date"])
        if pol.get(d)!=prior or pol.get(e)!=m["target_pct"]:mismatch.append({"meeting":m["number"],"decision_sgs":pol.get(d),"effective_sgs":pol.get(e),"expected_prior":prior,"expected_target":m["target_pct"]})
        prior=m["target_pct"]
    if mismatch:raise ValueError("Rate mismatch "+str(mismatch))
    return out[1],recs
def market():
    root="https://www.ipeadata.gov.br/api/odata4/";code="GM366_IBVSP366"
    raw,mr=get(root+f"Metadados('{code}')");m=json.loads(raw);m=m["value"][0] if "value" in m else m
    if m["SERCODIGO"]!=code or "ibovespa" not in m["SERNOME"].lower() or "fechamento" not in m["SERNOME"].lower():raise ValueError("Wrong index")
    u=root+f"ValoresSerie(SERCODIGO='{code}')?"+urlencode({"$filter":"VALDATA ge 2019-01-01T00:00:00-03:00 and VALDATA lt 2026-12-01T00:00:00-03:00"})
    raw,rec=get(u,limit=8_000_000);obj=json.loads(raw)
    if any(k.endswith("nextLink") for k in obj):raise ValueError("Pagination")
    p={};outside=0
    for row in obj["value"]:
        if row["SERCODIGO"]!=code:raise ValueError("Wrong row")
        d=date.fromisoformat(row["VALDATA"][:10]);v=row["VALVALOR"]
        if v is None:continue
        if not date(2019,1,1)<=d<=date(2026,11,30):outside+=1;continue
        if d in p or not math.isfinite(float(v)) or float(v)<=0:raise ValueError("Invalid index row")
        p[d]=float(v)
    if xc.__version__!="4.13.1":raise ValueError("Calendar version")
    cal=xc.get_calendar("BVMF",start="2018-12-01",end="2026-12-15")
    dates=[x.date() for x in cal.sessions_in_range("2019-01-01","2026-11-30")]
    missing=sorted(set(dates)-p.keys());extra=sorted(p.keys()-set(dates))
    return p,dates,{"metadata":mr,"observations":rec,"series":code,"name":m["SERNOME"],"source":m.get("FNTNOME"),"outside":outside,"sessions":len(dates),"missing":[str(x) for x in missing],"extra":[str(x) for x in extra],"calendar":xc.__version__}
def dlt(a,b,k=0):return None if a is None or b is None else round(b[k]-a[k],8)
def sgn(x):return None if x is None else 1 if x>1e-8 else -1 if x< -1e-8 else 0
def delta_stats(vals):
    v=[x for x in vals if x is not None]
    return {"n":len(v),"mean_signed":st.mean(v) if v else None,"mean_abs":st.mean(map(abs,v)) if v else None,"median_abs":st.median(map(abs,v)) if v else None,"sign":dict(Counter(str(sgn(x)) for x in v))}
def summarize(rows):
    groups={}
    for b in ("0","1"):
        for cat in ("all","exact","nonzero","above","below"):
            sel=[x for x in rows if x["bases"][b]["discrepancy_bp"] is not None and (cat=="all" or (cat=="exact" and sgn(x["bases"][b]["discrepancy_bp"])==0) or (cat=="nonzero" and sgn(x["bases"][b]["discrepancy_bp"])!=0) or (cat=="above" and sgn(x["bases"][b]["discrepancy_bp"])==1) or (cat=="below" and sgn(x["bases"][b]["discrepancy_bp"])==-1))]
            z={"n":len(sel),"decision_directions":dict(Counter(x["direction"] for x in sel)),"discrepancy_bp":delta_stats([x["bases"][b]["discrepancy_bp"] for x in sel]),"horizons":{}}
            for h in ("a1","a5","a10"):
                z["horizons"][h]={k:delta_stats([x["bases"][b]["revisions"][h][k] for x in sel]) for k in ("median_pp","sd_pp","count")}
                z["horizons"][h]["market"]={k:delta_stats([x["market"].get(k) for x in sel]) for k in ("fx_"+h,"index_"+h)}
            q=[x["bases"][b] for x in sel if x["bases"][b]["revisions"]["a5"]["median_pp"] is not None and x["bases"][b]["revisions"]["a10"]["median_pp"] is not None]
            nz=[x for x in q if sgn(x["revisions"]["a5"]["median_pp"])!=0]
            z["persistence"]={"complete":len(q),"nonzero_a5":len(nz),"same_sign_a10":sum(sgn(x["revisions"]["a5"]["median_pp"])==sgn(x["revisions"]["a10"]["median_pp"]) for x in nz),"reverted_to_zero":sum(sgn(x["revisions"]["a10"]["median_pp"])==0 for x in nz),"opposite_sign":sum(sgn(x["revisions"]["a5"]["median_pp"])==-sgn(x["revisions"]["a10"]["median_pp"]) for x in nz),"a5_to_a10":delta_stats([x["revisions"]["a10"]["median_pp"]-x["revisions"]["a5"]["median_pp"] for x in q])}
            paired=[x for x in sel if x["next_actual"] is not None and all(x["bases"][b]["next_snapshots"][h] is not None for h in ("p1","a1","a5","a10"))]
            z["eventual_error"]={"n":len(paired),**{h:delta_stats([x["bases"][b]["next_snapshots"][h][0]-x["next_actual"] for x in paired]) for h in ("p1","a1","a5","a10")}}
            groups[b+":"+cat]=z
    matched=[x for x in rows if all(x["bases"][b]["discrepancy_bp"] is not None for b in ("0","1"))]
    paired={"n":len(matched),"discrepancy_sign_agreement":sum(sgn(x["bases"]["0"]["discrepancy_bp"])==sgn(x["bases"]["1"]["discrepancy_bp"]) for x in matched),"both_exact":sum(x["bases"]["0"]["discrepancy_bp"]==x["bases"]["1"]["discrepancy_bp"]==0 for x in matched),"base1_smaller_count":sum(x["bases"]["1"]["current_p1"][2]<x["bases"]["0"]["current_p1"][2] for x in matched),"different_median":sum(x["bases"]["0"]["current_p1"][0]!=x["bases"]["1"]["current_p1"][0] for x in matched)}
    paired["horizons"]={}
    for h in ("a1","a5","a10"):
        ms=[x for x in matched if all(x["bases"][b]["revisions"][h]["median_pp"] is not None for b in ("0","1"))]
        paired["horizons"][h]={"n":len(ms),"median_sign_agreement":sum(sgn(x["bases"]["0"]["revisions"][h]["median_pp"])==sgn(x["bases"]["1"]["revisions"][h]["median_pp"]) for x in ms),"base0_abs":delta_stats([x["bases"]["0"]["revisions"][h]["median_pp"] for x in ms]),"base1_abs":delta_stats([x["bases"]["1"]["revisions"][h]["median_pp"] for x in ms]),"unchanged_median_changed_sd":{b:sum(sgn(x["bases"][b]["revisions"][h]["median_pp"])==0 and sgn(x["bases"][b]["revisions"][h]["sd_pp"]) not in (0,None) for x in ms) for b in ("0","1")}}
    return {"groups":groups,"paired":paired}
def main():
    if [x["number"] for x in MEETINGS]!=list(range(220,283)):raise ValueError("Meeting coverage")
    fx,mrecs=macro();dates=sorted(fx)
    data,meta,recs=focus()
    try: ix,cal,ir=market()
    except Exception as e:ix,cal,ir={},[],{"status":"not_evaluable","reason":str(e)[:250]}
    rows=[];last=LEDGER["prior_target_pct"];prior_matches=0;prior_diffs=[]
    for i,m in enumerate(MEETINGS):
        nxt=MEETINGS[i+1] if i+1<len(MEETINGS) else LEDGER["next_horizon"];d=date.fromisoformat(m["decision_date"]);j=bisect.bisect_left(dates,d)
        if j<5 or j+10>=len(dates) or dates[j]!=d:raise ValueError("FX reference boundary")
        ds={"p5":dates[j-5],"p1":dates[j-1],"a1":dates[j+1],"a5":dates[j+5],"a10":dates[j+10]}
        if ds["a10"]>=date.fromisoformat(nxt["decision_date"]):raise ValueError("Next decision contaminates window")
        row={**m,"prior_target_pct":last,"direction":"hike" if m["target_pct"]>last else "cut" if m["target_pct"]<last else "hold","next_label":nxt["label"],"next_actual":nxt.get("target_pct"),"reference_dates":{k:str(v) for k,v in ds.items()},"bases":{},"market":{}}
        last=m["target_pct"]
        for b in (0,1):
            c=data.get((b,ds["p1"],m["label"]));c5=data.get((b,ds["p5"],m["label"]))
            snap={k:data.get((b,v,nxt["label"])) for k,v in ds.items()}
            q={"current_p1":c,"current_p5":c5,"discrepancy_bp":round((m["target_pct"]-c[0])*100,8) if c is not None else None,"current_pre_median_pp":dlt(c5,c),"next_snapshots":snap,"revisions":{h:{k:dlt(snap["p1"],snap[h],n) for n,k in enumerate(("median_pp","sd_pp","count"))} for h in ("a1","a5","a10")}}
            row["bases"][str(b)]=q
        for h in ("a1","a5","a10"):
            row["market"]["fx_"+h]=100*math.log(fx[ds[h]]/fx[d])
        k=bisect.bisect_left(cal,d)
        if k<len(cal) and cal[k]==d:
            for h,n in [("a1",1),("a5",5),("a10",10)]:
                w=cal[k:k+n+1]
                row["market"]["index_"+h]=100*math.log(ix[w[-1]]/ix[w[0]]) if len(w)==n+1 and all(x in ix for x in w) else None
        if i<56:
            old=PRIOR["rows"][i];q=row["bases"]["0"]
            checks={"prior_current_median_pct":q["current_p1"][0] if q["current_p1"] else None,"current_median_discrepancy_pp":q["discrepancy_bp"]/100 if q["discrepancy_bp"] is not None else None,"next_median_revision_a1_pp":q["revisions"]["a1"]["median_pp"],"next_median_revision_a5_pp":q["revisions"]["a5"]["median_pp"],"next_prior_median_pct":q["next_snapshots"]["p1"][0] if q["next_snapshots"]["p1"] else None,"fx_log_change_pct":row["market"]["fx_a1"]}
            for name,v in checks.items():
                if v is None or abs(v-old[name])>1e-7:prior_diffs.append({"number":m["number"],"field":name,"new":v,"old":old[name]})
                else:prior_matches+=1
        rows.append(row)
    guides=[]
    for g in json.loads((HERE/"guidance.json").read_text())["cases"]:
        src=next(x for x in rows if x["number"]==g["source_meeting"])
        for t in g["conditional_targets"]:
            actual=next(x for x in rows if x["number"]==t["meeting"])
            guides.append({**t,"source_meeting":src["number"],"conditional_minus_actual_pp":round(t["pct"]-actual["target_pct"],8),"actual_pct":actual["target_pct"],"bases":{str(b):{"source_snapshots":{k:data.get((b,date.fromisoformat(v),t["label"])) for k,v in src["reference_dates"].items()},"target_prior":actual["bases"][str(b)]["current_p1"],"target_discrepancy_bp":actual["bases"][str(b)]["discrepancy_bp"]} for b in (0,1)}})
    result={"schema":meta,"focus_receipts":recs,"macro_receipts":mrecs,"index_receipt":ir,"prior_checks":{"matches":prior_matches,"differences":prior_diffs},"coverage":{"meetings":len(rows),"forecast_rows":len(data),"by_base":{str(b):sum(k[0]==b for k in data) for b in (0,1)},"missing_current":{b:sum(x["bases"][b]["current_p1"] is None for x in rows) for b in ("0","1")}},"guidance":guides,"rows":rows,"summary":{k:summarize(v) for k,v in [("all",rows),("2019_2025",rows[:56]),("2026",rows[56:]),("excluding_2020",[x for x in rows if not x["decision_date"].startswith("2020")])]},"limits":["Current-vintage aggregate survey reference dates, not originally published before announcement, market-implied surprise, individual trajectories or confidence","Conditional guidance not promise; rate change not surprise; overlapping macro information and revisions","Next actual outcome comparison retrospective, no forecast model; future R8/2026 excluded","Market clocks distinct, no causal or astrological fit"]}
    emit("RESULT_META",{k:v for k,v in result.items() if k not in ("rows","summary")})
    for row in rows:emit("RESULT_ROW",row)
    for k,v in result["summary"].items():emit("RESULT_SUMMARY",{"period":k,"summary":v})
if __name__=="__main__":main()
