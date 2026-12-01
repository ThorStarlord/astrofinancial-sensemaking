"""Same-tenor nominal/real offered-yield compensation decomposition; research-only."""
import csv,io,json,math,statistics as st
from collections import Counter
from datetime import date
from pathlib import Path
import study as s
HERE=Path(__file__).resolve().parent
FAMILIES=("tesouro prefixado","tesouro ipca+")
def load():
    raw,m=s.get(s.API,1_000_000);obj=json.loads(raw)
    p=obj["result"]
    if not obj["success"] or p["id"]!="df56aa42-484a-4a59-8184-7676580c81e3" or p["license_id"]!="odc-odbl" or not p["isopen"]:raise ValueError("Rights/identity")
    match=[x for x in p["resources"] if x["id"]==s.ID and x["format"]=="CSV" and x["state"]=="active"]
    if len(match)!=1 or not match[0]["url"].startswith("https://www.tesourotransparente.gov.br/ckan/dataset/"):raise ValueError("Resource")
    b,rec=s.get(match[0]["url"],30_000_000)
    try:txt=b.decode("utf-8-sig")
    except UnicodeDecodeError:txt=b.decode("latin1")
    reader=csv.DictReader(io.StringIO(txt),delimiter=";")
    fields={s.norm(x):x for x in reader.fieldnames}
    req=["tipo titulo","data vencimento","data base","taxa compra manha","taxa venda manha"]
    if not set(req)<=fields.keys():raise ValueError("Schema")
    ds={k:{} for k in FAMILIES};selected=Counter();bad={k:Counter() for k in FAMILIES}
    for row in reader:
        k=s.norm(row[fields[req[0]]]);d=s.dt(row[fields[req[2]]])
        if k not in ds or not date(2019,1,1)<=d<=date(2026,11,30):continue
        selected[k]+=1;maturity=s.dt(row[fields[req[1]]])
        if maturity<=d:bad[k]["nonpositive maturity"]+=1;continue
        try:buy,sell=[s.num(row[fields[x]]) for x in req[3:5]]
        except (TypeError,ValueError):bad[k]["unavailable"]+=1;continue
        if not all(math.isfinite(v) and (-100 if k==FAMILIES[1] else 0)<v<100 for v in (buy,sell)):bad[k]["invalid rate"]+=1;continue
        if sell<buy:bad[k]["negative spread"]+=1;continue
        if maturity in ds[k].setdefault(d,{}):raise ValueError("Duplicate")
        ds[k][d][maturity]=(buy,sell)
    return ds,{"metadata":m,"csv":rec,"resource_modified":match[0].get("last_modified"),"license":p["license_id"],"selected":dict(selected),"accepted":{k:sum(map(len,v.values())) for k,v in ds.items()},"dates":{k:len(v) for k,v in ds.items()},"exclusions":{k:dict(v) for k,v in bad.items()}}
def curve(panel,dates,tenor,gap):
    chosen=[]
    for d in dates:
        days=sorted(((m-d).days,m) for m in panel.get(d,{}))
        if not days:return None,"missing date"
        below=[x for x in days if x[0]<=tenor];above=[x for x in days if x[0]>=tenor]
        if not below or not above:return None,"unbracketed"
        lo,hi=below[-1],above[0]
        if hi[0]-lo[0]>gap:return None,"bracket too wide"
        w=(tenor-lo[0])/(hi[0]-lo[0]) if hi[0]!=lo[0] else 0
        chosen.append((lo[1],hi[1],(1-w)*s.mid(panel[d][lo[1]])+w*s.mid(panel[d][hi[1]])))
    if len({x[:2] for x in chosen})!=1:return None,"bracket changes"
    return {"bracket":[str(v) for v in chosen[0][:2]],"values":[v[2] for v in chosen]},None
def stats(rows,key):
    sel=[x[key] for x in rows if x[key]["eligible"]]
    return {"n":len(sel),"ineligible":dict(Counter(x[key]["reason"] for x in rows if not x[key]["eligible"])),
            "components":{k:{w:s.stat([r[w][k] for r in sel]) for w in ("before","after")} for k in ("nominal","real","compensation")},
            "after_larger":{k:sum(abs(x["after"][k])>abs(x["before"][k]) for x in sel) for k in ("nominal","real","compensation")},
            "real_larger_than_compensation_after":sum(abs(x["after"]["real"])>abs(x["after"]["compensation"]) for x in sel)}
def main():
    ds,rec=load()
    prior=json.loads((HERE/"event-rows.json").read_text())
    source=json.loads((HERE/"source-receipt.json").read_text())
    events=json.loads(s.PRIOR.read_text())
    cal=[x.date() for x in s.xc.get_calendar("BVMF",start="2018-12-01",end="2026-12-15").sessions_in_range("2019-01-01","2026-11-30")]
    if s.xc.__version__!="4.13.1":raise ValueError("Calendar")
    re=s.analyze(ds[FAMILIES[0]],events,cal)
    if re!=prior:raise ValueError("Prior nominal event rows differ")
    rec["prior_nominal_event_rows_reproduced"]=len(re);rec["same_csv_sha256"]=source["source"]["csv"]["sha256"]==rec["csv"]["sha256"]
    rows=[]
    keys=[f"{t}_{g}" for t in (730,1095,1460,1825) for g in (1096,1827)]
    for p in prior:
        dates=[date.fromisoformat(d) for d in p["dates"][:3]]
        r={"number":p["number"],"date":p["date"],"discrepancy_bp":p["discrepancy_bp"]}
        for key in keys:
            t,g=map(int,key.split("_"))
            n,nerr=curve(ds[FAMILIES[0]],dates,t,1096);real,rerr=curve(ds[FAMILIES[1]],dates,t,g)
            if not n or not real:
                r[key]={"eligible":False,"reason":"nominal "+nerr if not n else "real "+rerr};continue
            nv=[10000*math.log1p(x/100) for x in n["values"]];rv=[10000*math.log1p(x/100) for x in real["values"]];cv=[a-b for a,b in zip(nv,rv)]
            q={"eligible":True,"nominal_bracket":n["bracket"],"real_bracket":real["bracket"]}
            for w,i,j in (("before",0,1),("after",1,2)):
                q[w]={k:v[j]-v[i] for k,v in [("nominal",nv),("real",rv),("compensation",cv)]}
                if abs(q[w]["nominal"]-q[w]["real"]-q[w]["compensation"])>1e-9:raise ValueError("Decomposition identity")
            if t in (730,1460):
                orig=p[f"tenor{t}"]
                if orig is None or n["bracket"]!=orig["bracket"] or abs((n["values"][1]-n["values"][0])*100-orig["before_bp"])>1e-7 or abs((n["values"][2]-n["values"][1])*100-orig["after_bp"])>1e-7:raise ValueError("Nominal interpolation replay")
            r[key]=q
        rows.append(r)
    groups={"all":rows,"exact":[r for r in rows if r["discrepancy_bp"]==0],"nonzero":[r for r in rows if r["discrepancy_bp"]!=0],"excluding_2020":[r for r in rows if not r["date"].startswith("2020")],"2026":[r for r in rows if r["date"].startswith("2026")]}
    print("REAL_SOURCE "+json.dumps(rec,sort_keys=True,allow_nan=False),flush=True)
    for row in rows:print("REAL_ROW "+json.dumps(row,sort_keys=True,allow_nan=False),flush=True)
    for k,v in groups.items():print("REAL_SUMMARY "+json.dumps({"group":k,"n":len(v),"stats":{key:stats(v,key) for key in keys}},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
