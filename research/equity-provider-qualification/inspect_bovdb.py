"""Inspect the officially advertised BovDB research archive in isolated temporary storage.

No data or price series is printed or retained. No model is fitted.
"""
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
TICKERS=("BBAS3","PETR4","BNBR3","CMIG4","ITUB4","PRIO3","IBOV")

def main():
    with open(sys.argv[1],newline="",encoding="utf-8") as f:
        expected={r["timestamp"][:10] for r in csv.DictReader(f)}
    assert len(expected)==501
    report={"protocol":"bovdb-archive-inspection","license":"CC BY-NC 4.0 as described by BovDB authors; private noncommercial analysis; no redistribution",
            "expected_sessions":501,"source":"https://github.com/Ginfofinance/BovDbV3repository"}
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
            # The actual archive has ticker.ticker, not the documented cd_ticker.
            if not {"id_ticker","ticker"}<={c.lower() for c in schemas["ticker"]} or not {"id_ticker","date","close","factor"}<={c.lower() for c in schemas["price"]}:
                raise ValueError("Documented schema mismatch; see actual schema above")
            report["series"]={}
            for ticker in TICKERS:
                ids=con.execute("SELECT id_ticker FROM ticker WHERE ticker=?",(ticker,)).fetchall()
                entry={"matching_ticker_ids":len(ids)}
                if len(ids)==1:
                    tid=ids[0][0]
                    span=con.execute("SELECT min(date), max(date) FROM price WHERE id_ticker=?",(tid,)).fetchone()
                    rows=con.execute("SELECT date, close, factor FROM price WHERE id_ticker=? AND date BETWEEN ? AND ? ORDER BY date",(tid,"2024-01-02","2025-12-30")).fetchall()
                    dates={str(x[0])[:10] for x in rows}
                    valid=[x for x in rows if x[1] is not None and x[2] is not None and math.isfinite(float(x[1])) and math.isfinite(float(x[2])) and float(x[1])>0 and float(x[2])>0]
                    entry.update({"first_available":span[0],"last_available":span[1],"rows":len(rows),"unique_dates":len(dates),
                                  "missing_expected":len(expected-dates),"extra_dates":len(dates-expected),
                                  "invalid":len(rows)-len(valid),"distinct_factors":len({float(x[2]) for x in valid})})
                    if ticker=="BBAS3":
                        before=[x for x in valid if str(x[0])[:10]=="2024-04-15"]
                        after=[x for x in valid if str(x[0])[:10]=="2024-04-16"]
                        if len(before)==len(after)==1:
                            _,p0,f0=before[0];_,p1,f1=after[0]
                            raw=float(p1)/float(p0);adj=(float(p1)/float(f1))/(float(p0)/float(f0))
                            entry["split_witness"]={"raw_simple_return_pct":100*(raw-1),"factor_adjusted_simple_return_pct":100*(adj-1),
                                                    "factor_ratio_before_to_after":float(f0)/float(f1),
                                                    "raw_matches_reported_closes":abs(float(p0)-56.46)<0.02 and abs(float(p1)-27.91)<0.02}
                report["series"][ticker]=entry
        report["limits"]=["Source documents split/bonus factor, not full cash entitlement adjustment.",
                          "Exact coverage is not a license or independent market validation.",
                          "No historical outcomes fitted, no raw price or factor rows retained."]
        print(json.dumps(report,indent=2,allow_nan=False),flush=True)

if __name__=="__main__": main()
