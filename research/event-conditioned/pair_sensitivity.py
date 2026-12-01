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

from bisect import bisect_left
def analyze(con,report,expected):
    if report["archive"]["sha256"]!=EXPECTED_HASH:raise ValueError("Archive hash mismatch")
    evs=json.loads((Path(__file__).parent/"events.json").read_text())["events"]
    panel={};screen={};report["series"]={}
    for t in TICKERS:
        ids=con.execute("SELECT id_ticker FROM ticker WHERE ticker=?",(t,)).fetchall()
        if len(ids)!=1:raise ValueError("Ticker identity")
        tid=ids[0][0];p={}
        for d,v,f in con.execute("SELECT date,close,factor FROM price WHERE id_ticker=? AND date BETWEEN ? AND ? ORDER BY date",(tid,START,END)):
            d=str(d)[:10];v=float(v);f=float(f)
            if d in p or not all(math.isfinite(k) and k>0 for k in (v,f)):raise ValueError("Invalid price/factor")
            p[d]=(v,f)
        if set(p)!=set(expected):raise ValueError("Calendar coverage differs")
        dates={str(x[0])[:10] for x in con.execute("SELECT date FROM eventprice WHERE id_ticker=? AND date BETWEEN ? AND ?",(tid,"2021-12-27","2024-01-05"))}
        changes={b for a,b in zip(expected,expected[1:]) if p[a][1]!=p[b][1]}
        excluded=set()
        for d in dates|changes:
            i=bisect_left(expected,d);excluded.update(expected[max(0,i-1):min(len(expected),i+2)])
        panel[t]=p;screen[t]=excluded
        report["series"][t]={"excluded_sessions":len(excluded),"rows":len(p),"event_dates":len(dates),"factor_changes":len(changes)}
    ix,receipt=index()
    series={"bank":{},"oil":{},"index":{}}
    for a,b in zip(expected,expected[1:]):
        if a not in ix or b not in ix:raise ValueError("Missing index endpoint")
        series["index"][b]=math.log(ix[b]/ix[a])
        for k,t,u in [("bank","BBAS3","ITUB4"),("oil","PETR4","PRIO3")]:
            if a in screen[t]|screen[u] or b in screen[t]|screen[u]:continue
            if any(panel[x][a][1]!=panel[x][b][1] for x in (t,u)):raise ValueError("Unscreened transition")
            series[k][b]=math.log(panel[t][b][0]/panel[t][a][0])-math.log(panel[u][b][0]/panel[u][a][0])
    if len(expected)!=498 or len(set(series["bank"])&set(series["oil"]))!=283:raise ValueError("Joint sample changed")
    report["coverage"]={"sessions":len(expected),"returns":{k:len(v) for k,v in series.items()},"joint_returns":283,"index_receipt":receipt,"index_extra_in_range":sorted(set(ix)-set(expected))}
    def sign(x):return "positive" if x>0 else "negative" if x<0 else "zero"
    rows=[];actual=[]
    for e in evs:
        i=bisect_left(expected,e["date"])
        if i>=len(expected) or expected[i]!=e["date"]:raise ValueError("Not a session")
        windows={"one":(expected[i:i+1],expected[i+1:i+2])}
        if e["kind"]=="copom":windows["five"]=(expected[i-4:i+1],expected[i+1:i+6])
        direction="hike" if e.get("change_bp",0)>0 else "cut" if e.get("change_bp",0)<0 else "hold"
        row={"id":e["id"],"date":e["date"],"kind":e["kind"],"direction":direction,"windows":{}}
        for h,(pre,post) in windows.items():
            res={}
            for k,p in series.items():
                a=[x for x in pre if x not in p];b=[x for x in post if x not in p]
                x=None if a else sum(p[z] for z in pre);y=None if b else sum(p[z] for z in post)
                res[k]={"paired":x is not None and y is not None,"missing_before":a,"missing_after":b,"before_sign":sign(x) if x is not None else None,"after_sign":sign(y) if y is not None else None}
                if x is not None and y is not None:actual.append((e["kind"],direction,h,k,x,y))
            row["windows"][h]=res
        rows.append(row)
    groups={}
    for kind,dirs in [("copom",("all","hike","hold","cut")),("petroleum",("all",))]:
        for direction in dirs:
            for h in ("one","five") if kind=="copom" else ("one",):
                res={}
                for k in series:
                    pairs=[(x,y) for a,b,c,d,x,y in actual if a==kind and c==h and d==k and (direction=="all" or direction==b)]
                    z={"n":len(pairs)}
                    if len(pairs)>=2:
                        p,q=zip(*pairs)
                        z.update(mean_signed_before=st.mean(p),mean_signed_after=st.mean(q),mean_absolute_before=st.mean(map(abs,p)),mean_absolute_after=st.mean(map(abs,q)),after_abs_greater=sum(abs(y)>abs(x) for x,y in pairs),same_sign=sum(x*y>0 for x,y in pairs))
                    else:z["status"]="insufficient paired events for aggregate magnitudes"
                    res[k]=z
                groups[f"{kind}:{direction}:{h}"]=res
    report["events"]=rows;report["summary"]=groups
    report["limits"]=["Supplemental pair-specific coverage; cross-sector summaries are different samples","No causal effect, total returns, surprise estimate, predictive or astrological model","Index comparison excludes no constituent-specific event windows; index methodology and concurrent events remain rivals"]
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
        print("SENSITIVITY_RESULT "+json.dumps(report,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__": main()
