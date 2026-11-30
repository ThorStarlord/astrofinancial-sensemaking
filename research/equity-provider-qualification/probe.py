"""Bounded read-only source probe; never fit models or publish raw quote rows."""
import collections
import hashlib
import json
import math
from datetime import date
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE="https://benac.com.br/api/datalake.php"
START,END="2024-01-02","2025-12-30"
UA="AstrofinancialSensemakingResearch/1.0"

def request(url, method="GET", cap=8_000_000):
    with urlopen(Request(url, method=method, headers={"User-Agent":UA,"Accept":"application/json, */*"}),timeout=25) as r:
        info={"status":r.status,"content_type":r.headers.get("Content-Type"),"content_length":r.headers.get("Content-Length")}
        if method=="HEAD": return info,None
        body=r.read(cap+1)
        if len(body)>cap: raise ValueError("Response exceeds bounded limit")
        info["response_sha256"]=hashlib.sha256(body).hexdigest()
        info["bytes"]=len(body)
        return info,body

def header_probe(url):
    try:
        info,_=request(url,"HEAD")
        return info
    except HTTPError as e:
        return {"http_error":e.code}
    except Exception as e:
        return {"error_type":type(e).__name__}

def field(row,*names):
    lookup={str(k).lower():k for k in row}
    for n in names:
        if n.lower() in lookup: return row[lookup[n.lower()]]
    return None

def probe(ticker, expected):
    query=urlencode({"tf":"diario","ticker":ticker,"from":START,"to":END,"limit":"5000","order":"asc"})
    try:
        info,raw=request(BASE+"?"+query)
        obj=json.loads(raw)
        if not isinstance(obj,dict): return {"transport":info,"schema":"not an object"}
        rows=obj.get("data")
        result={"transport":info,"status":str(obj.get("status"))[:80],"response_keys":sorted(obj),"truncated":obj.get("truncado")}
        if not isinstance(rows,list) or not all(isinstance(x,dict) for x in rows):
            return result
        result["row_count"]=len(rows)
        result["row_fields"]=sorted(set(k for row in rows for k in row))
        # Identify source groups before considering any outcomes; never combine duplicate providers.
        groups=collections.defaultdict(list)
        unidentified=0
        for row in rows:
            symbol=str(field(row,"ticker","symbol","ativo","papel") or "").upper()
            if symbol not in {ticker,ticker+".SA","BMFBOVESPA:"+ticker,"B3:"+ticker}:
                unidentified+=1
                continue
            src=field(row,"source","fonte","provider","id_arquivo","arquivo","dataset")
            groups[str(src)[:120] if src is not None else "unidentified"].append(row)
        result["non_exact_ticker_or_unrecognized_rows"]=unidentified
        out={}
        for name,g in sorted(groups.items()):
            dates=collections.Counter()
            closes={}
            bad=0
            for row in g:
                d=str(field(row,"date","data","datetime","timestamp") or "")[:10]
                try:
                    date.fromisoformat(d)
                    p=float(field(row,"close","fechamento","adj_close","adjusted_close"))
                    if not math.isfinite(p) or p<=0: raise ValueError()
                except (TypeError,ValueError): bad+=1;continue
                dates[d]+=1
                closes[d]=p
            report={"n":len(g),"valid_dates":len(dates),"duplicates":sum(n-1 for n in dates.values()),"invalid":bad,
                    "missing_expected":len(expected-set(dates)),"extra_dates":len(set(dates)-expected),
                    "first":min(dates,default=None),"last":max(dates,default=None)}
            if ticker=="BBAS3" and dates["2024-04-15"]==dates["2024-04-16"]==1:
                observed=closes["2024-04-16"]/closes["2024-04-15"]
                report["split_witness"]={"simple_return_pct":100*(observed-1),
                  "difference_from_known_raw_ratio":abs(observed-27.91/56.46),
                  "difference_from_known_split_adjusted_ratio":abs(observed-2*27.91/56.46)}
            out[name]=report
        result["series_groups"]=out
        return result
    except HTTPError as e:
        return {"http_error":e.code}
    except Exception as e:
        return {"error_type":type(e).__name__}

if __name__=="__main__":
    import sys,csv
    with open(sys.argv[1],newline="",encoding="utf-8") as f:
        expected={r["timestamp"][:10] for r in csv.DictReader(f)}
    assert len(expected)==501
    result={"protocol":"equity-provider-qualification","expected_sessions":len(expected),
            "source_documentation":"https://www.benac.com.br/datalake",
            "benac":{t:probe(t,expected) for t in ["BBAS3","PETR4"]},
            "dadosdemercado_advertised_archive_head":header_probe("https://api.dadosdemercado.com.br/dumps/quotes-5y-2026-11-29.jsonl.zip"),
            "bovdb_v3_advertised_mirror_head":header_probe("https://www.dropbox.com/scl/fi/sris4tnltenf0twm20vt2/Database_define.rar?rlkey=0dnjx3xn7efdigc1neibe4kee&st=att3x9re&dl=1"),
            "limits":["No prices or raw responses published; no model fitting.","A complete series or matching split ratio does not establish cash-action adjustment or underlying rights.","HEAD success is not actual archive acquisition; no bulk archive downloaded."]}
    print(json.dumps(result,indent=2,allow_nan=False))
