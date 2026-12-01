"""Public cash-basis Treasury flow inquiry, no personal transaction data."""
import bisect,csv,hashlib,io,json,math,re,statistics as st,unicodedata
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date,datetime
from decimal import Decimal,InvalidOperation
from pathlib import Path
from urllib.request import Request,urlopen
import exchange_calendars as xc
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
START=date(2019,1,1);STOP=date(2026,10,31);END=date(2026,11,30)
PKGS={"sales":("vendas-do-tesouro-direto","f0468ecc-ae97-4287-89c2-6d8139fb4343","e5f90e3a-8f8d-4895-9c56-4bb2f7877920"),"early":("resgates-do-tesouro-direto","f30db6e4-6123-416c-b094-be8dfc823601","30c2b3f5-6edd-499a-8514-062bfda0f61a"),"maturity":("resgates-do-tesouro-direto","f30db6e4-6123-416c-b094-be8dfc823601","9180ec46-5d73-49ab-bd26-f16e2b323f74"),"coupon":("resgates-do-tesouro-direto","f30db6e4-6123-416c-b094-be8dfc823601","de2af5cf-9dbd-4566-b933-da6871cce030")}
FAMS={"tesouro selic":"selic","tesouro prefixado":"fixed","tesouro prefixado com juros semestrais":"fixed","tesouro ipca+":"ipca","tesouro ipca+ com juros semestrais":"ipca","tesouro educa+":"payout","tesouro renda+ aposentadoria extra":"payout","tesouro renda+":"payout","tesouro igpm+ com juros semestrais":"igpm","tesouro igp-m+ com juros semestrais":"igpm","tesouro igp-m + com juros semestrais":"igpm"}
FAMS["tesouro reserva"]="reserve"
GROUPS=["selic","fixed","ipca","payout","igpm","reserve","unclassified"]
KINDS=list(PKGS)
def norm(s):return unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().strip().lower()
def get(u,lim):
    with urlopen(Request(u,headers={"User-Agent":"AstrofinancialSensemakingResearch/1.0"}),timeout=90) as r:
        raw=r.read(lim+1)
        if r.status!=200 or len(raw)>lim:raise ValueError("source size/status")
    return raw,{"url":u,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def dt(s):return datetime.strptime(s.strip(),"%d/%m/%Y").date()
def num(s):
    a=s.strip()
    if "," in a:a=a.replace(".","").replace(",",".")
    if not re.fullmatch(r"-?\d+(?:\.\d+)?",a):raise ValueError("Unknown decimal format "+a[:60])
    return Decimal(a)
def identify(fields,candidates,required=True):
    match=[fields[x] for x in candidates if x in fields]
    if len(match)==1:return match[0]
    if not match and not required:return None
    raise ValueError("Unexpected or ambiguous column: "+str(candidates)+" "+str(fields))
def load(kind):
    name,pid,rid=PKGS[kind];raw,meta=get("https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id="+name,2_000_000);obj=json.loads(raw);p=obj["result"]
    if not obj["success"] or p["id"]!=pid or p["license_id"]!="odc-odbl" or not p["isopen"]:raise ValueError("Rights or identity")
    rs=[x for x in p["resources"] if x["id"]==rid and x["format"]=="CSV" and x["state"]=="active"]
    if len(rs)!=1 or not rs[0]["url"].startswith("https://www.tesourotransparente.gov.br/ckan/dataset/"):raise ValueError("Resource identity")
    b,receipt=get(rs[0]["url"],20_000_000)
    try:txt=b.decode("utf-8-sig");enc="utf-8-sig"
    except UnicodeDecodeError:txt=b.decode("latin1");enc="latin1"
    reader=csv.DictReader(io.StringIO(txt),delimiter=";");f={norm(k):k for k in reader.fieldnames}
    print("HEADER "+json.dumps({"kind":kind,"fields":reader.fieldnames}),flush=True)
    t=identify(f,["tipo titulo","tipo de titulo","titulo"]);m=identify(f,["data vencimento","vencimento do titulo","data de vencimento","vencimento","data vencimento titulo"])
    d=identify(f,["data de liquidacao da venda"] if kind=="sales" else ["data resgate"])
    v=identify(f,["valor","valor total","valor financeiro","valor venda","valor recompra","valor resgate","valor pagamento","valor cupom","valor (r$)"])
    q=identify(f,["quantidade","quantidade titulo","quantidade titulos","quantidade de titulos","quantidade vendida","quantidade recomprada"],kind in ("sales","early"))
    u=identify(f,["pu","preco unitario","pu venda","pu recompra","pu resgate","pu (r$)"],False)
    rows={};dates=set();types=Counter();family_cash=defaultdict(Decimal);n=selected=0;bad=Counter();key_counts=Counter();residuals=[];outside=Counter();negative=[]
    for a in reader:
        n+=1;date0=dt(a[d]);dates.add(date0)
        if not START<=date0<=END:continue
        selected+=1;k=norm(a[t]);types[k]+=1
        if k not in FAMS:bad["unclassified family"]+=1
        mat=dt(a[m]);val=num(a[v]);qty=num(a[q]) if q and a[q].strip() else None;pu=num(a[u]) if u and a[u].strip() else None
        if val<0 or (qty is not None and qty<0):
            bad["negative cash or quantity"]+=1;negative.append(float(val))
        if kind in ("sales","early") and (qty is None or qty<=0 or val<=0):bad["nonpositive/missing voluntary amount or qty"]+=1
        if kind in ("sales","early") and mat<=date0:bad["at/after stated maturity"]+=1
        if pu is not None and qty is not None and qty>0 and pu>0:
            delta=abs(val-pu*qty);residuals.append(float(delta));bound=abs(pu)*Decimal(".1")+abs(qty)*Decimal(".000001")+Decimal(".02")
            if delta>bound:bad["PU*Q residual over nominal truncation bound"]+=1
        if pu is not None and pu<=0:bad["nonpositive PU"]+=1
        if date0<=STOP:family_cash[k]+=val
        key=(date0,k,mat);key_counts[key]+=1
        old=rows.setdefault(key,[Decimal(0),Decimal(0),0,0])
        old[0]+=val
        if qty is not None:old[1]+=qty;old[2]+=1
        old[3]+=1
    if not dates or not rows:raise ValueError("Empty source")
    return rows,{"kind":kind,"metadata":meta,"csv":receipt,"encoding":enc,"fields":reader.fieldnames,"license":p["license_id"],"modified":rs[0].get("last_modified"),"source_rows":n,"source_min":str(min(dates)),"source_max":str(max(dates)),"selected_rows":selected,"unique_keys":len(rows),"duplicate_extra_rows":sum(v-1 for v in key_counts.values()),"types":dict(types),"family_cash_through_oct2026":{k:float(v) for k,v in family_cash.items()},"flags":dict(bad),"negative_cash_total":sum(negative),"residual":{"n":len(residuals),"max_brl":max(residuals) if residuals else None,"median_brl":st.median(residuals) if residuals else None}}
def make_daily(rows):
    daily={};issues={}
    for (d,k,m),(v,q,n,c) in rows.items():
        x=daily.setdefault(d,{g:Decimal(0) for g in GROUPS});x[FAMS.get(k,"unclassified")]+=v
        issues[d,k,m]=(v,q,n,c)
    return daily,issues
def stat(v):
    return {"n":len(v),"mean":st.mean(v) if v else None,"median":st.median(v) if v else None,"mean_abs":st.mean(map(abs,v)) if v else None,"positive":sum(x>1e-8 for x in v),"negative":sum(x< -1e-8 for x in v),"zero":sum(abs(x)<=1e-8 for x in v)}
def corr(x,y):
    return st.correlation(x,y) if len(x)>=3 and st.variance(x)>0 and st.variance(y)>0 else None
def window(daily,ds):
    vals={k:{g:float(sum(daily[k].get(d,{}).get(g,Decimal(0)) for d in ds)) for g in GROUPS} for k in KINDS}
    totals={k:sum(v.values()) for k,v in vals.items()}
    return {"cash":vals,"total":totals,"voluntary_net":totals["sales"]-totals["early"],"net_recorded":totals["sales"]-totals["early"]-totals["maturity"]-totals["coupon"],"sales_share":{g:vals["sales"][g]/totals["sales"] if totals["sales"]>0 else None for g in GROUPS},"early_share":{g:vals["early"][g]/totals["early"] if totals["early"]>0 else None for g in GROUPS}}
def same_issue(panel,dates0,dates1,k,m):
    out=[]
    for ds in (dates0,dates1):
        rows=[panel.get((d,k,m)) for d in ds]
        if any(r is None or r[2]!=r[3] or r[1]<=0 or r[0]<=0 for r in rows):return None
        v=sum(r[0] for r in rows);q=sum(r[1] for r in rows)
        out.append((float(v),float(q),float(v/q)))
    (v0,q0,p0),(v1,q1,p1)=out
    qe=(p0+p1)/2*(q1-q0);pe=(q0+q1)/2*(p1-p0)
    if not math.isclose(v1-v0,qe+pe,abs_tol=1e-5,rel_tol=1e-10):raise ValueError("Decomposition")
    return {"cash":[v0,v1],"qty":[q0,q1],"effective_price":[p0,p1],"quantity_effect_brl":qe,"price_effect_brl":pe,"cash_change_brl":v1-v0}
def summary(rows):
    eligible=[r for r in rows if r["eligible"]];out={"events":len(rows),"eligible":len(eligible),"unavailable":dict(Counter(r["reason"] for r in rows if not r["eligible"]))}
    out["total_changes"]={k:stat([r["after"]["total"][k]-r["before"]["total"][k] for r in eligible]) for k in KINDS}
    out["net_change_scaled"]=stat([r["net_change_scaled"] for r in eligible])
    out["mean_total_brl"]={k:[st.mean([r[w]["total"][k] for r in eligible]) if eligible else None for w in ("before","after")] for k in KINDS}
    for side in ("sales","early"):
        s=side+"_share";z={}
        for g in GROUPS:
            ss=[r for r in eligible if r["before"][s][g] is not None and r["after"][s][g] is not None]
            v=[100*(r["after"][s][g]-r["before"][s][g]) for r in ss]
            z[g]={"share_change_pp":stat(v),"corr":{k:{"n":len(ss),"r":corr(v,[r[k] for r in ss])} for k in ("discrepancy_bp","short_yield_bp","long_yield_bp")}}
        out[s]=z
    out["net_correlations"]={k:{"n":len(eligible),"r":corr([r["net_change_scaled"] for r in eligible],[r[k] for r in eligible])} for k in ("discrepancy_bp","short_yield_bp","long_yield_bp")}
    out["same_issue"]={}
    for k in ("short","long"):
        for side in ("sales","early"):
            ss=[r["issue"][k][side] for r in eligible if r["issue"][k][side] is not None]
            out["same_issue"][k+"_"+side]={"n":len(ss),"cash_change":stat([x["cash_change_brl"] for x in ss]),"quantity_change":stat([x["qty"][1]-x["qty"][0] for x in ss]),"price_effect":stat([x["price_effect_brl"] for x in ss]),"quantity_effect":stat([x["quantity_effect_brl"] for x in ss]),"qty_dominates":sum(abs(x["quantity_effect_brl"])>abs(x["price_effect_brl"]) for x in ss)}
    return out
def main():
    if xc.__version__!="4.13.1":raise ValueError("Calendar version")
    with ThreadPoolExecutor(max_workers=2) as ex:raw=dict(zip(KINDS,ex.map(load,KINDS)))
    receipts={k:r[1] for k,r in raw.items()};daily={};issues={}
    for k in KINDS:daily[k],issues[k]=make_daily(raw[k][0])
    cal=[x.date() for x in xc.get_calendar("BVMF",start="2018-12-01",end="2026-12-15").sessions_in_range("2019-01-01","2026-11-30")]
    cover={k:{"dates":len(daily[k]),"missing_candidate_dates":[str(x) for x in sorted(set(cal)-daily[k].keys())] if k in ("sales","early") else None,"extra_dates":[str(x) for x in sorted(daily[k].keys()-set(cal))]} for k in KINDS}
    commonmax=min(date.fromisoformat(receipts[k]["source_max"]) for k in ("sales","early"))
    if commonmax<STOP:raise ValueError("Incomplete planned monthly period")
    dates=sorted(set().union(*[set(daily[k]) for k in KINDS]));month={}
    for year in range(2019,2027):
        for mon in range(1,13):
            ds=[d for d in dates if d.year==year and d.month==mon and START<=d<=STOP]
            if not ds:continue
            month[f"{year}-{mon:02d}"]=window(daily,ds)
    periods={}
    for y in range(2019,2026):periods[str(y)]=window(daily,[d for d in dates if d.year==y])
    for y in (2025,2026):periods[str(y)+"_jan_oct"]=window(daily,[d for d in dates if d.year==y and d.month<=10])
    prior=json.loads((ROOT/"market-repricing/event-rows.json").read_text())
    if [r["number"] for r in prior]!=list(range(220,283)):raise ValueError("Prior meeting identities")
    rows=[]
    for p in prior:
        t=date.fromisoformat(p["date"]);i=bisect.bisect_left(cal,t)
        if i<5 or i+5>=len(cal) or cal[i]!=t:raise ValueError("Calendar event")
        b,a=cal[i-5:i],cal[i+1:i+6]
        r={"number":p["number"],"date":p["date"],"direction":p["direction"],"discrepancy_bp":p["discrepancy_bp"],"short_yield_bp":p["short"]["after_bp"],"long_yield_bp":p["long"]["after_bp"],"before_dates":[str(d) for d in b],"after_dates":[str(d) for d in a]}
        missing=[f"{k}:{d}" for k in ("sales","early") for d in b+a if d not in daily[k]]
        if missing:r.update(eligible=False,reason="missing program reference date",missing=missing);rows.append(r);continue
        r.update(eligible=True,before=window(daily,b),after=window(daily,a),issue={})
        gross=sum(r[w]["total"][k] for w in ("before","after") for k in ("sales","early"))
        if gross<=0:raise ValueError("No positive gross cash")
        r["net_change_scaled"]=100*(r["after"]["voluntary_net"]-r["before"]["voluntary_net"])/gross
        for k in ("short","long"):
            r["issue"][k]={side:same_issue(issues[side],b,a,"tesouro prefixado",date.fromisoformat(p[k]["maturity"])) for side in ("sales","early")}
        rows.append(r)
    groups={"all":rows,"exact":[r for r in rows if r["discrepancy_bp"]==0],"nonzero":[r for r in rows if r["discrepancy_bp"]!=0],"excluding_2020":[r for r in rows if not r["date"].startswith("2020")],"2026":[r for r in rows if r["date"].startswith("2026")]}
    print("SOURCE "+json.dumps({"receipts":receipts,"calendar":cover,"candidate_sessions":len(cal),"monthly_cutoff":str(STOP)},sort_keys=True,allow_nan=False),flush=True)
    for k,v in periods.items():print("PERIOD "+json.dumps({"period":k,**v},sort_keys=True,allow_nan=False),flush=True)
    for k,v in month.items():print("MONTH "+json.dumps({"period":k,**v},sort_keys=True,allow_nan=False),flush=True)
    for r in rows:print("EVENT "+json.dumps(r,sort_keys=True,allow_nan=False),flush=True)
    for k,v in groups.items():print("SUMMARY "+json.dumps({"group":k,**summary(v)},sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
