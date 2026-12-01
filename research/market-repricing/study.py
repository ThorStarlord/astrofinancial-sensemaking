"""Official Treasury nominal zero-coupon offered-yield repricing; not DI or causal shock."""
import bisect,csv,hashlib,io,json,math,re,statistics as st,unicodedata
from collections import Counter
from datetime import date,datetime
from pathlib import Path
from urllib.request import Request,urlopen
import exchange_calendars as xc
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"expectation-revision"/"event-rows.json"
API="https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=taxas-dos-titulos-ofertados-pelo-tesouro-direto"
ID="796d2059-14e9-44e3-80c9-2d9e30b405c1"
def get(url,lim):
    with urlopen(Request(url,headers={"User-Agent":"AstrofinancialSensemakingResearch/1.0"}),timeout=60) as resp:
        b=resp.read(lim+1)
        if resp.status!=200 or len(b)>lim:raise ValueError("Source bound/status")
    return b,{"url":url,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def norm(s):
    return unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().strip().lower()
def dt(s):return datetime.strptime(s,"%d/%m/%Y").date()
def num(s):
    return float(s.replace(".","").replace(",","."))
def load():
    raw,m=get(API,1_000_000);x=json.loads(raw)
    if not x["success"]:raise ValueError("CKAN failure")
    p=x["result"]
    if p["id"]!="df56aa42-484a-4a59-8184-7676580c81e3" or p["license_id"]!="odc-odbl" or not p["isopen"]:raise ValueError("Rights/identity changed")
    matches=[v for v in p["resources"] if v["id"]==ID and v["format"]=="CSV" and v["state"]=="active"]
    if len(matches)!=1:raise ValueError("CSV resource")
    u=matches[0]["url"]
    if not u.startswith("https://www.tesourotransparente.gov.br/ckan/dataset/"):raise ValueError("Unexpected resource host")
    b,rec=get(u,30_000_000)
    try:txt=b.decode("utf-8-sig");enc="utf-8-sig"
    except UnicodeDecodeError:txt=b.decode("latin1");enc="latin1"
    reader=csv.DictReader(io.StringIO(txt),delimiter=";")
    fields={norm(k):k for k in reader.fieldnames}
    print("FIELDS "+json.dumps(fields),flush=True)
    req=["tipo titulo","data vencimento","data base","taxa compra manha","taxa venda manha"]
    if not set(req)<=fields.keys():raise ValueError("Unexpected schema")
    n=0;selected=0;d={};bad=Counter();types=Counter();all_dates=set()
    for row in reader:
        n+=1;t=row[fields[req[0]]].strip();types[t]+=1
        base=dt(row[fields[req[2]]]);all_dates.add(base)
        if norm(t)!="tesouro prefixado" or not date(2019,1,1)<=base<=date(2026,11,30):continue
        mat=dt(row[fields[req[1]]]);selected+=1
        if mat<=base:bad["nonpositive maturity"]+=1;continue
        try:buy,sell=[num(row[fields[k]]) for k in req[3:5]]
        except (TypeError,ValueError):bad["unavailable yield"]+=1;continue
        if not all(math.isfinite(v) and 0<v<100 for v in (buy,sell)):bad["invalid rate"]+=1;continue
        if sell<buy:bad["negative spread"]+=1;continue
        if mat in d.setdefault(base,{}):raise ValueError("Duplicate date/maturity")
        d[base][mat]=(buy,sell)
    return d,{"metadata":m,"csv":rec,"package_id":p["id"],"license":p["license_id"],"resource_id":ID,"resource_modified":matches[0].get("last_modified"),"encoding":enc,"fields":reader.fieldnames,"source_rows":n,"source_types":dict(types),"source_date_min":str(min(all_dates)),"source_date_max":str(max(all_dates)),"selected_rows":selected,"accepted_rows":sum(map(len,d.values())),"exclusions":dict(bad),"selected_dates":len(d)}
def mid(q):return (q[0]+q[1])/2
def bp(x):return round(x*100,8)
def sign(x):return 1 if x>1e-8 else -1 if x< -1e-8 else 0
def stat(v):
    return {"n":len(v),"mean":st.mean(v) if v else None,"mean_abs":st.mean(map(abs,v)) if v else None,"median_abs":st.median(map(abs,v)) if v else None,"sign":dict(Counter(str(sign(x)) for x in v))}
def corr(x,y):
    return st.correlation(x,y) if len(x)>=3 and st.variance(x)>0 and st.variance(y)>0 else None
def pair(dates,p,mat):
    b,t,a=dates[:3]
    x,y,z=[p[k][mat] for k in (b,t,a)]
    q={"maturity":str(mat),"days_at_decision":(mat-t).days,"before_bp":bp(mid(y)-mid(x)),"after_bp":bp(mid(z)-mid(y)),"buy_before_bp":bp(y[0]-x[0]),"buy_after_bp":bp(z[0]-y[0]),"sell_before_bp":bp(y[1]-x[1]),"sell_after_bp":bp(z[1]-y[1]),"spread_bp":[bp(v[1]-v[0]) for v in (x,y,z)]}
    q["after5_bp"]=bp(mid(p[dates[-1]][mat])-mid(y)) if len(dates)==7 and all(mat in p.get(k,{}) for k in dates[1:]) else None
    return q
def interp(p,b,t,a,tenor):
    chosen=[]
    for d in (b,t,a):
        days=sorted(((m-d).days,m) for m in p.get(d,{}))
        below=[(v,m) for v,m in days if v<=tenor];above=[(v,m) for v,m in days if v>=tenor]
        if not below or not above:return None
        lo,hi=below[-1],above[0]
        if hi[0]-lo[0]>1096:return None
        w=(tenor-lo[0])/(hi[0]-lo[0]) if hi[0]!=lo[0] else 0
        chosen.append((lo[1],hi[1],(1-w)*mid(p[d][lo[1]])+w*mid(p[d][hi[1]])))
    if len({(x[0],x[1]) for x in chosen})!=1:return None
    x,y,z=chosen
    return {"bracket":[str(x[0]),str(x[1])],"before_bp":bp(y[2]-x[2]),"after_bp":bp(z[2]-y[2])}
def analyze(p,events,cal):
    out=[]
    for e in events:
        t=date.fromisoformat(e["decision_date"]);i=bisect.bisect_left(cal,t)
        if i==0 or i+5>=len(cal) or cal[i]!=t:raise ValueError("Event not on calendar")
        dates=cal[i-1:i+6];b,t,a=dates[:3]
        shared=set(p.get(b,{}))&set(p.get(t,{}))&set(p.get(a,{}))
        short=sorted(m for m in shared if 365<=(m-t).days<=1095)
        long=sorted(m for m in shared if 1095<(m-t).days<=2557)
        q={"number":e["number"],"date":str(t),"dates":[str(v) for v in dates],"direction":e["direction"],"discrepancy_bp":e["bases"]["0"]["discrepancy_bp"],"base1_discrepancy_bp":e["bases"]["1"]["discrepancy_bp"],"next_revision_a5_pp":e["bases"]["0"]["revisions"]["a5"]["median_pp"],"index_a1_pct":e["market"]["index_a1"],"fx_a1_pct":e["market"]["fx_a1"],"common_maturities":len(shared),"short":pair(dates,p,short[0]) if short else None,"long":pair(dates,p,long[-1]) if long else None,"tenor730":interp(p,b,t,a,730),"tenor1460":interp(p,b,t,a,1460)}
        q["slope"]=None if q["short"] is None or q["long"] is None else {k:round(q["long"][k]-q["short"][k],8) for k in ("before_bp","after_bp")}
        out.append(q)
    return out
def summarize(rows):
    out={}
    for key in ("short","long","tenor730","tenor1460","slope"):
        sel=[r for r in rows if r[key] is not None];x=[r[key]["before_bp"] for r in sel];y=[r[key]["after_bp"] for r in sel]
        z={"n":len(sel),"before":stat(x),"after":stat(y),"after_abs_larger":sum(abs(b)>abs(a) for a,b in zip(x,y)),"after5":stat([r[key]["after5_bp"] for r in sel if r[key].get("after5_bp") is not None]),"quadrant":dict(Counter(f"yield_{sign(r[key]['after_bp'])}:index_{sign(r['index_a1_pct'])}" for r in sel if r["index_a1_pct"] is not None))}
        for field in ("discrepancy_bp","next_revision_a5_pp","index_a1_pct","fx_a1_pct","base1_discrepancy_bp"):
            ss=[r for r in sel if r[field] is not None]
            z[field]={"n":len(ss),"r":corr([r[key]["after_bp"] for r in ss],[r[field] for r in ss])}
        if key in ("short","long"):
            z["buy_after"]=stat([r[key]["buy_after_bp"] for r in sel]);z["sell_after"]=stat([r[key]["sell_after_bp"] for r in sel])
            z["spread"]=stat([v for r in sel for v in r[key]["spread_bp"]])
            z["mid_buy_sell_sign_agree"]=sum(sign(r[key]["after_bp"])==sign(r[key]["buy_after_bp"])==sign(r[key]["sell_after_bp"]) for r in sel)
        out[key]=z
    return out
def main():
    if xc.__version__!="4.13.1":raise ValueError("Calendar")
    p,rec=load();events=json.loads(PRIOR.read_text())
    if [r["number"] for r in events]!=list(range(220,283)):raise ValueError("Prior event identities")
    cal=[x.date() for x in xc.get_calendar("BVMF",start="2018-12-01",end="2026-12-15").sessions_in_range("2019-01-01","2026-11-30")]
    rec["calendar"]={"sessions":len(cal),"missing_any_prefixado_dates":[str(x) for x in sorted(set(cal)-p.keys())],"extra_dates":[str(x) for x in sorted(p.keys()-set(cal))],"version":xc.__version__}
    rows=analyze(p,events,cal)
    groups={"all":rows,"exact":[r for r in rows if not r["discrepancy_bp"]],"nonzero":[r for r in rows if r["discrepancy_bp"]],"excluding_2020":[r for r in rows if not r["date"].startswith("2020")],"2026":[r for r in rows if r["date"].startswith("2026")]}
    for k in ("hike","hold","cut"):groups[k]=[r for r in rows if r["direction"]==k]
    print("SOURCE "+json.dumps(rec,sort_keys=True,allow_nan=False),flush=True)
    for r in rows:print("ROW "+json.dumps(r,sort_keys=True,allow_nan=False),flush=True)
    for k,v in groups.items():print("SUMMARY "+json.dumps({"group":k,"n":len(v),"stats":summarize(v)},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
