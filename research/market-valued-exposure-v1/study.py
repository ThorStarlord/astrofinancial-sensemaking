"""Research-only reference valuation; never fill missing prices or pool unlike units."""
import csv
import io
import json
import runpy
from calendar import monthrange
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
old = runpy.run_path(str(ROOT / "issue-stock-reconciliation-v1/study.py"))
get, norm, num, require = (old[k] for k in ("get", "norm", "num", "require"))
MONTHS = old["MONTHS"]
ZERO = D(0)
QUOTE_PKG = "df56aa42-484a-4a59-8184-7676580c81e3"
QUOTE_RES = "796d2059-14e9-44e3-80c9-2d9e30b405c1"
ALIAS = {"tesouro renda+": "tesouro renda+ aposentadoria extra"}


def endpoint(m):
    y, month = map(int,m.split("-"))
    return f"{m}-{monthrange(y,month)[1]:02d}"


def read_quotes():
    raw,mh = get(old["BASE"]+"api/3/action/package_show?id=taxas-dos-titulos-ofertados-pelo-tesouro-direto",2_000_000)
    obj=json.loads(raw)
    p=obj["result"]
    require(obj["success"] and p["id"]==QUOTE_PKG and p["license_id"]=="odc-odbl" and p["isopen"],"quote identity/license")
    rs=[r for r in p["resources"] if r["id"]==QUOTE_RES and r["format"].upper()=="CSV" and r["state"]=="active"]
    require(len(rs)==1,"quote resource")
    b,sha=get(rs[0]["url"],30_000_000)
    try: txt=b.decode("utf-8-sig"); enc="utf-8-sig"
    except UnicodeDecodeError: txt=b.decode("latin1"); enc="latin1"
    reader=csv.DictReader(io.StringIO(txt),delimiter=";")
    f={norm(x):x for x in reader.fieldnames}
    require(set(f)=={"tipo titulo","data vencimento","data base","taxa compra manha","taxa venda manha",
                      "pu compra manha","pu venda manha","pu base manha"},"quote schema")
    quotes,flags,counts={},Counter(),Counter()
    targets={endpoint(m) for m in MONTHS}
    n=0
    for row in reader:
        n+=1
        date=datetime.strptime(row[f["data base"]].strip(),"%d/%m/%Y").date().isoformat()
        if date not in targets: continue
        k=(date[:7],norm(row[f["tipo titulo"]]),datetime.strptime(row[f["data vencimento"]].strip(),"%d/%m/%Y").date().isoformat())
        require(k not in quotes,"duplicate endpoint quote key")
        counts[date]+=1
        try:
            price=num(row[f["pu base manha"]])
            if price<=0: flags["nonpositive"]+=1; price=None
        except ValueError:
            flags["missing_or_invalid"]+=1; price=None
        quotes[k]=price
    return quotes,{"url":rs[0]["url"],"sha256":sha,"metadata_sha256":mh,"bytes":len(b),
                   "modified":rs[0].get("last_modified"),"license":p["license_id"],"encoding":enc,
                   "headers":reader.fieldnames,"source_rows":n,"endpoint_rows":dict(counts),"flags":dict(flags)}


def mark(stock, quotes, month, alias=False):
    rows={}
    for k,(v,q,pu) in stock.items():
        m,label,mat=k
        if m!=month: continue
        qk=k
        reason="exact"
        if label=="tesouro reserva":
            price=None
            reason="separate_par_product"
        else:
            if alias and label in ALIAS:
                candidate=(m,ALIAS[label],mat)
                require(not(k in quotes and candidate in quotes),"alias collision")
                if k not in quotes and candidate in quotes:
                    qk=candidate; reason="qualified_label_alias"
            price=quotes.get(qk)
            if price is None: reason="invalid_base_price" if qk in quotes else "no_exact_date_key"
        rows[k[1:]]={"reported_accrual":v,"qty":q,"accrual_pu":pu,"base_pu":price,
                     "mark":q*price if price is not None else None,"status":reason}
    return rows


def summarize(rows):
    covered=[r for r in rows if r["mark"] is not None]
    total=sum((r["reported_accrual"] for r in rows),ZERO)
    accrual=sum((r["reported_accrual"] for r in covered),ZERO)
    marked=sum((r["mark"] for r in covered),ZERO)
    missing=defaultdict(lambda:{"n":0,"accrual":ZERO})
    for r in rows:
        if r["mark"] is None:
            z=missing[r["status"]];z["n"]+=1;z["accrual"]+=r["reported_accrual"]
    return {"n":len(rows),"covered_n":len(covered),"total_accrual":total,"covered_accrual":accrual,
            "covered_mark":marked,"gap":marked-accrual,"gap_pct_covered":D(100)*(marked-accrual)/accrual if accrual else None,
            "coverage_pct_accrual":D(100)*accrual/total if total else None,
            "missing_accrual":total-accrual,"missing":dict(missing)}


def transition(a,b,flows,month):
    common=sorted(k for k in set(a)&set(b) if a[k]["mark"] is not None and b[k]["mark"] is not None)
    vals=defaultdict(D)
    for k in common:
        x,y=a[k],b[k]
        dq=y["qty"]-x["qty"]
        mq=(x["qty"]+y["qty"])/2
        dp=y["base_pu"]-x["base_pu"]
        qeffect=(x["base_pu"]+y["base_pu"])*dq/2
        peffect=mq*dp
        mchange=y["mark"]-x["mark"]
        require(mchange==qeffect+peffect,"market decomposition")
        aq,ap,ar=old["decompose"]((x["reported_accrual"],x["qty"],x["accrual_pu"]),
                                  (y["reported_accrual"],y["qty"],y["accrual_pu"]))
        for field,value in (("market_open",x["mark"]),("market_close",y["mark"]),("market_change",mchange),
                            ("market_quantity_effect",qeffect),("market_price_effect",peffect),
                            ("accrual_open",x["reported_accrual"]),("accrual_close",y["reported_accrual"]),
                            ("accrual_quantity_effect",aq),("accrual_pu_effect",ap),("accrual_reporting_effect",ar)):
            vals[field]+=value
    vals["accrual_change"]=vals["accrual_close"]-vals["accrual_open"]
    vals["gap_change"]=vals["market_change"]-vals["accrual_change"]
    require(vals["market_change"]==vals["market_quantity_effect"]+vals["market_price_effect"],"aggregate market identity")
    require(vals["accrual_change"]==vals["accrual_quantity_effect"]+vals["accrual_pu_effect"]+vals["accrual_reporting_effect"],"aggregate accrual identity")
    opening={k for k,v in a.items() if v["mark"] is not None}
    ac=sum((a[k]["reported_accrual"] for k in opening),ZERO)
    mk=sum((a[k]["mark"] for k in opening),ZERO)
    intensity={}
    for side in old["KINDS"]:
        f={k[1:]:v[0] for k,v in flows[side].items() if k[0]==month}
        cash=sum(f.values(),ZERO)
        eligible=sum((v for k,v in f.items() if k in opening),ZERO)
        intensity[side]={"all_cash":cash,"covered_cash":eligible,"uncovered_cash":cash-eligible,
                         "cash_over_accrual_pct":D(100)*eligible/ac if ac else None,
                         "cash_over_mark_pct":D(100)*eligible/mk if mk else None}
    opening_keys=set(a);closing_keys=set(b)
    return {"month":month,"common_marked_n":len(common),"opening_n":len(a),"closing_n":len(b),
            "opening_marked_n":len(opening),"closing_marked_n":sum(r["mark"] is not None for r in b.values()),
            "opening_only_keys":sorted(opening_keys-closing_keys),"closing_only_keys":sorted(closing_keys-opening_keys),
            "common":dict(vals),"opening_covered_accrual":ac,"opening_covered_mark":mk,
            "cash_intensity":intensity}


def analyze(stock,quotes,flows):
    endpoints={}
    mapped={}
    for m in MONTHS:
        exact=mark(stock,quotes,m)
        a=mark(stock,quotes,m,alias=True)
        mapped[m]=a
        families={label:summarize([v for k,v in a.items() if k[0]==label]) for label in sorted({k[0] for k in a})}
        largest=sorted([(k,v) for k,v in a.items() if v["mark"] is not None],
                       key=lambda kv:abs(kv[1]["mark"]-kv[1]["reported_accrual"]),reverse=True)[:3]
        endpoints[m]={"quote_date":endpoint(m),"exact":summarize(list(exact.values())),
                      "alias":summarize(list(a.values())),"by_label":families,
                      "largest_absolute_gaps":[{"key":k,"accrual":v["reported_accrual"],"mark":v["mark"],
                           "gap":v["mark"]-v["reported_accrual"]} for k,v in largest]}
    nominal=[(k,v) for k,v in mapped[MONTHS[0]].items() if k[0]=="tesouro prefixado"]
    selected=sorted(nominal,key=lambda kv:kv[1]["reported_accrual"],reverse=True)[:2]
    examples=[{"key":k,"months":{m:mapped[m].get(k) for m in MONTHS}} for k,_ in selected]
    return {"endpoints":endpoints,"transitions":[transition(mapped[a],mapped[b],flows,b) for a,b in zip(MONTHS,MONTHS[1:])],
            "nominal_examples":examples}


def main():
    with ThreadPoolExecutor(max_workers=2) as ex:
        loaded=dict(zip(old["PKGS"],ex.map(old["load"],old["PKGS"])))
    stock=loaded["stock"][0]
    flows={k:loaded[k][0] for k in old["KINDS"]}
    quotes,quote_receipt=read_quotes()
    receipts={k:v[1] for k,v in loaded.items()}
    prior=json.loads((ROOT/"issue-stock-reconciliation-v1/result.json").read_text(encoding="utf-8"))
    opp=json.loads((ROOT/"exposure-opportunity-v1/result.json").read_text(encoding="utf-8"))
    for k,v in receipts.items(): v["matches_prior"]=v["sha256"]==prior["receipts"][k]["sha256"]
    quote_receipt["matches_prior"]=quote_receipt["sha256"]==opp["sources"]["quotes"]["sha256"]
    result=analyze(stock,quotes,flows)
    checks=[]
    for p,t in zip(prior["months"],result["transitions"]):
        for k in old["KINDS"]:
            diff=t["cash_intensity"][k]["all_cash"]-D(p["totals_brl"][k])
            checks.append({"month":t["month"],"kind":k,"difference":diff,"within_cent":abs(diff)<=D(".01")})
    stock_prior=json.loads((ROOT/"stock-exposure-v1/stock-source-receipt.json").read_text(encoding="utf-8"))
    for m,e in result["endpoints"].items():
        diff=e["alias"]["total_accrual"]-D(str(stock_prior["result"]["stock_bn"][m]))*D(10**9)
        checks.append({"month":m,"kind":"stock","difference":diff,"within_cent":abs(diff)<=D(".01")})
    print("RESULT "+json.dumps({"sources":{**receipts,"quotes":quote_receipt},"checks":checks,**result},default=str,separators=(",",":")),flush=True)


if __name__=="__main__":
    main()
