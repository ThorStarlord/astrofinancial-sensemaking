import csv
import hashlib
import json
import math
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from urllib.request import Request, urlopen

URL="https://www.dropbox.com/scl/fi/sris4tnltenf0twm20vt2/Database_define.rar?rlkey=0dnjx3xn7efdigc1neibe4kee&st=att3x9re&dl=1"
MAX_DOWNLOAD=300_000_000
MAX_DB=5_000_000_000
TICKERS=("BBAS3","ITUB4","PETR4","PRIO3")


import statistics as st
import exchange_calendars as xc
from datetime import date
from collections import Counter
from urllib.parse import urlencode
START,END="2022-01-03","2023-12-28"
EXPECTED_HASH="d9472a983a5f6193e6e32687f3910a5e5f5ce38e298df88c299bfb370fc56924"
ROOT="https://www.ipeadata.gov.br/api/odata4/"
def index():
    def fetch(path):
        url=ROOT+path
        with urlopen(Request(url,headers={"Accept":"application/json","User-Agent":"AstrofinancialSensemakingResearch/1.0"}),timeout=45) as r:
            b=r.read(8_000_001)
        if len(b)>8_000_000: raise ValueError("Index bound")
        obj=json.loads(b)
        if obj.get("@odata.nextLink"): raise ValueError("Pagination")
        return obj,{"url":url,"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)}
    code="GM366_IBVSP366"
    m,mr=fetch(f"Metadados('{code}')")
    if "value" in m: m=m["value"][0]
    if m["SERCODIGO"]!=code or "ibovespa" not in m["SERNOME"].lower() or "fechamento" not in m["SERNOME"].lower(): raise ValueError("Wrong index")
    x,xr=fetch(f"ValoresSerie(SERCODIGO='{code}')?"+urlencode({"$filter":"VALDATA ge 2022-01-01T00:00:00-03:00 and VALDATA lt 2024-01-01T00:00:00-03:00"}))
    p={};outside=0
    for row in x["value"]:
        if row["SERCODIGO"]!=code: raise ValueError("Wrong row")
        d=row["VALDATA"][:10];v=row["VALVALOR"]
        if v is None: continue
        if not START<=d<=END: outside+=1;continue
        if d in p or not math.isfinite(float(v)) or float(v)<=0: raise ValueError("Invalid index row")
        p[d]=float(v)
    return p,{"metadata":mr,"observations":xr,"series":code,"name":m["SERNOME"],"source":m.get("FNTNOME"),"outside_requested_range_count":outside}
def summary(x,y):
    n=len(x)
    if n<3:return {"n":n,"status":"not_evaluable"}
    return {"n":n,"correlation":st.correlation(x,y),"same_sign":sum(a*b>0 for a,b in zip(x,y)),"spread_sd":st.stdev(a-b for a,b in zip(x,y)),"spread_mean":st.mean(a-b for a,b in zip(x,y))}
def regress(x,y,xt,yt):
    if len(x)<30 or len(xt)<30:return {"status":"not_evaluable","train_n":len(x),"evaluation_n":len(xt)}
    beta=st.covariance(x,y)/st.variance(x);alpha=st.mean(y)-beta*st.mean(x)
    return {"train_n":len(x),"evaluation_n":len(xt),"intercept":alpha,"beta":beta,"eval_mse":st.mean((b-alpha-beta*a)**2 for a,b in zip(xt,yt)),"eval_zero_mse":st.mean(b*b for b in yt),"eval_mean_mse":st.mean((b-st.mean(y))**2 for b in yt)}
def analyze(con,report,expected):
    if report["archive"]["sha256"]!=EXPECTED_HASH:raise ValueError("Archive digest differs from prior inspection")
    panel={};events={};report["series"]={}
    for t in TICKERS:
        ids=con.execute("SELECT id_ticker FROM ticker WHERE ticker=?",(t,)).fetchall()
        if len(ids)!=1:raise ValueError("Ticker ambiguity")
        tid=ids[0][0]; rows=con.execute("SELECT date,close,factor FROM price WHERE id_ticker=? AND date BETWEEN ? AND ? ORDER BY date",(tid,START,END)).fetchall()
        p={}
        for d,v,f in rows:
            d=str(d)[:10];date.fromisoformat(d);v=float(v);f=float(f)
            if d in p or not all(math.isfinite(k) and k>0 for k in (v,f)):raise ValueError("Invalid price or factor")
            p[d]=(v,f)
        e=con.execute("SELECT ep.date,ep.id_event,e.description,e.ds_bovespa,ep.applied FROM eventprice ep LEFT JOIN event e ON ep.id_event=e.id_event WHERE ep.id_ticker=? AND ep.date BETWEEN ? AND ? ORDER BY ep.date",(tid,"2021-12-27","2024-01-05")).fetchall()
        ev={str(a[0])[:10] for a in e}; counts=Counter(str((a[1],a[2],a[3],a[4])) for a in e)
        changes={b for a,b in zip(expected,expected[1:]) if a in p and b in p and p[a][1]!=p[b][1]}
        panel[t]=p;events[t]=ev|changes
        report["series"][t]={"rows":len(p),"missing":sorted(set(expected)-p.keys()),"extra":sorted(p.keys()-set(expected)),"event_dates":len(ev),"factor_change_dates":len(changes),"event_labels":dict(counts),"event_factor_exact_overlap":len(ev&changes)}
    # Event or factor change date mapped conservatively to nearest following session; exclude surrounding endpoints.
    excluded=set()
    from bisect import bisect_left
    for d in set().union(*events.values()):
        i=bisect_left(expected,d)
        for j in range(max(0,i-1),min(len(expected),i+2)):excluded.add(expected[j])
    returns={t:{} for t in TICKERS}
    for a,b in zip(expected,expected[1:]):
        if a in excluded or b in excluded or any(a not in panel[t] or b not in panel[t] for t in TICKERS):continue
        for t in TICKERS:
            v0,f0=panel[t][a];v1,f1=panel[t][b]
            if f0!=f1:raise ValueError("Unscreened factor transition")
            returns[t][b]=math.log(v1/v0)
    dates=sorted(returns[TICKERS[0]])
    report["coverage"]={"expected_sessions":len(expected),"candidate_adjacent_returns":len(expected)-1,"excluded_event_or_neighbour_sessions":len(excluded),"common_event_screened_returns":len(dates),"removed_adjacent_returns":len(expected)-1-len(dates),"train_2022":sum(d.startswith("2022") for d in dates),"evaluation_2023":sum(d.startswith("2023") for d in dates)}
    if len(dates)<200:raise ValueError("Insufficient common observations")
    pairs=[("BBAS3","ITUB4"),("PETR4","PRIO3"),("BBAS3","PETR4"),("BBAS3","PRIO3"),("ITUB4","PETR4"),("ITUB4","PRIO3")]
    report["pairwise"]={}
    for a,b in pairs:
        report["pairwise"][a+"-"+b]={key:summary([returns[a][d] for d in dd],[returns[b][d] for d in dd]) for key,dd in [("all",dates),("2022",[d for d in dates if d.startswith("2022")]),("2023",[d for d in dates if d.startswith("2023")])]}
    bank={d:returns["BBAS3"][d]-returns["ITUB4"][d] for d in dates};oil={d:returns["PETR4"][d]-returns["PRIO3"][d] for d in dates}
    report["paired_spread_comovement"]={k:summary([bank[d] for d in dd],[oil[d] for d in dd]) for k,dd in [("all",dates),("2022",[d for d in dates if d.startswith("2022")]),("2023",[d for d in dates if d.startswith("2023")])]}
    train=[d for d in dates if d.startswith("2022")];ev=[d for d in dates if d.startswith("2023")]
    report["peer_contemporaneous_explanation"]={a:regress([returns[b][d] for d in train],[returns[a][d] for d in train],[returns[b][d] for d in ev],[returns[a][d] for d in ev]) for a,b in pairs[:2]}
    try:
        ix,receipt=index();ireturn={b:math.log(ix[b]/ix[a]) for a,b in zip(expected,expected[1:]) if a in ix and b in ix and b in bank};tr=[d for d in train if d in ireturn];te=[d for d in ev if d in ireturn]
        report["index"]={"receipt":receipt,"missing_sessions":sorted(set(expected)-ix.keys()),"extra_dates":sorted(ix.keys()-set(expected)),"common_returns":len(ireturn),"explanatory":{t:regress([ireturn[d] for d in tr],[returns[t][d] for d in tr],[ireturn[d] for d in te],[returns[t][d] for d in te]) for t in TICKERS},"peer_same_index_sample":{a:regress([returns[b][d] for d in tr],[returns[a][d] for d in tr],[returns[b][d] for d in te],[returns[a][d] for d in te]) for a,b in pairs[:2]}}
    except Exception as e:report["index"]={"status":"not_evaluable","error":type(e).__name__,"reason":str(e)[:200]}
    report["limits"]=["CC BY-NC research only, aggregates not underlying price rows; underlying rights not independently guaranteed","Known-event-screened raw close changes when factors constant, not total returns; event ledger may omit distributions","Current archive revision and calendar library, not point-in-time dataset; known event screen retrospective","Contemporaneous peer/index explains co-movement, not prediction; no astrology fit, no causal ownership effect"]
def main():
    if xc.__version__!="4.13.1":raise ValueError("Calendar version mismatch")
    expected=[str(x.date()) for x in xc.get_calendar("BVMF").sessions_in_range(START,END)]
    report={"source":"https://github.com/Ginfofinance/BovDbV3repository","license":"CC BY-NC 4.0, noncommercial research only","period":[START,END],"calendar_version":xc.__version__}
    with tempfile.TemporaryDirectory(prefix="bovdb-",dir=os.environ.get("RUNNER_TEMP")) as tmp:
        root=Path(tmp); archive=root/"database.rar"
        digest=hashlib.sha256(); count=0
        with urlopen(Request(URL,headers={"User-Agent":"AstrofinancialSensemakingResearch/1.0"}),timeout=40) as resp:
            declared=resp.headers.get("Content-Length")
            if declared and int(declared)>MAX_DOWNLOAD: raise ValueError("Archive exceeds declared download bound")
            with archive.open("wb") as out:
                while block:=resp.read(1024*1024):
                    count+=len(block)
                    if count>MAX_DOWNLOAD: raise ValueError("Archive exceeds actual download bound")
                    digest.update(block);out.write(block)
        with archive.open("rb") as f:
            magic=f.read(8)
        if not (magic.startswith(b"Rar!\x1a\x07") or magic.startswith(b"PK\x03\x04")):
            raise ValueError("Not a supported archive")
        report["archive"]={"bytes":count,"sha256":digest.hexdigest()}
        print("ARCHIVE "+json.dumps(report["archive"]),flush=True)
        exe=shutil.which("7z") or shutil.which("7zz")
        if not exe: raise ValueError("7z not installed")
        listing=subprocess.run([exe,"l","-slt",str(archive)],check=True,capture_output=True,text=True,timeout=90).stdout
        if "----------" not in listing: raise ValueError("Archive listing not recognized")
        entries=[]
        for section in listing.split("----------",1)[1].strip().split("\n\n"):
            info=dict(line.split(" = ",1) for line in section.splitlines() if " = " in line)
            name=info.get("Path","").replace("\\","/")
            if name.lower().endswith((".db",".sqlite",".sqlite3")) and info.get("Folder")!="+": entries.append((info.get("Path"),name,int(info.get("Size",0))))
        if len(entries)!=1: raise ValueError(f"Expected exactly one database member, found {len(entries)}")
        original,name,size=entries[0]
        member=PurePosixPath(name)
        if member.is_absolute() or ".." in member.parts or ":" in name or size<=0 or size>MAX_DB or shutil.disk_usage(root).free<size+500_000_000:
            raise ValueError("Unsafe member or expanded database exceeds budget")
        report["database_member"]={"basename":member.name,"uncompressed_bytes":size}
        outdir=root/"db";outdir.mkdir()
        result=subprocess.run([exe,"e","-y","-spd",f"-o{outdir}",str(archive),original],capture_output=True,text=True,timeout=180)
        if result.returncode:
            # Some 7-Zip builds do not decode all RAR variants; use installed unrar if available.
            unrar=shutil.which("unrar")
            if not unrar: raise ValueError("Archive member extraction failed")
            result=subprocess.run([unrar,"e","-o+",str(archive),original,str(outdir)+"/"],capture_output=True,text=True,timeout=180)
            if result.returncode: raise ValueError("Archive member extraction failed with both decoders")
        db=outdir/member.name
        if not db.is_file() or db.is_symlink() or db.stat().st_size!=size: raise ValueError("Extracted member mismatch")
        with db.open("rb") as f:
            if f.read(16)!=b"SQLite format 3\x00": raise ValueError("Not SQLite")
        with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as con:
            con.execute("PRAGMA query_only=ON")
            tables={n for (n,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            report["tables"]=sorted(tables)
            if not {"ticker","price"}<=tables: raise ValueError("Documented database tables absent")
            schemas={t:[row[1] for row in con.execute(f"PRAGMA table_info({t})")] for t in ("ticker","price","event","eventprice","type") if t in tables}
            report["columns"]=schemas
            print("SCHEMA "+json.dumps({"tables":report["tables"],"columns":schemas,"database_member":report["database_member"]}),flush=True)
            analyze(con,report,expected)
        print("PRICE_RESULT "+json.dumps(report,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__": main()
