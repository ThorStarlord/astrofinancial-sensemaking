"""Acquire official public-use archives and print schema metadata only (never responses)."""
import csv, hashlib, io, json, re, tempfile, zipfile
from pathlib import Path
from urllib.request import Request,urlopen
from openpyxl import load_workbook
WEEKS=(61,63)
def fetch(week,target):
    url=f"https://www2.census.gov/programs-surveys/demo/datasets/hhp/2023/wk{week}/HPS_Week{week}_PUF_CSV.zip"
    h=hashlib.sha256();n=0
    with urlopen(Request(url,headers={"User-Agent":"AstrofinancialSensemakingResearch/0.5"}),timeout=60) as r, target.open("wb") as f:
        if r.status!=200:raise ValueError("Archive response not 200")
        while True:
            chunk=r.read(1024*1024)
            if not chunk:break
            n+=len(chunk)
            if n>150_000_000:raise ValueError("Archive exceeds protocol cap")
            h.update(chunk);f.write(chunk)
    return {"url":url,"bytes":n,"sha256":h.hexdigest(),"status":200}
def inspect(week,target,receipt):
    with zipfile.ZipFile(target) as z:
        files=z.namelist()
        data=[n for n in files if n.lower().endswith(".csv") and "rep" not in Path(n).name.lower()]
        dictionaries=[n for n in files if n.lower().endswith(".xlsx")]
        if len(data)!=1 or len(dictionaries)!=1:raise ValueError(f"Archive schema unexpected: {files}")
        with z.open(data[0]) as f:
            columns=next(csv.reader(io.TextIOWrapper(f,encoding="utf-8-sig")))
        wb=load_workbook(io.BytesIO(z.read(dictionaries[0])),read_only=True,data_only=True)
        hits=[]
        for s in wb:
            for i,row in enumerate(s.iter_rows(values_only=True),1):
                vals=[str(v) for v in row if v is not None]
                line=" | ".join(vals)
                if re.search(r"(?i)inflat|price increases?|price change|stress|usual household expenses|expense difficulty|friends and/or family|friends or family|delay major purchases|credit cards|spending needs|person weight|replicate weight",line):
                    hits.append([s.title,i,line[:500]])
        print("HPS_SCHEMA "+json.dumps({"week":week,"receipt":receipt,"members":files,"columns":[x for x in columns if re.search(r"(?i)price|prc|infl|expns|spn|weight|income|week|cope",x)],"dictionary_hits":hits[:120]},sort_keys=True),flush=True)
def main():
    with tempfile.TemporaryDirectory() as tmp:
        for week in WEEKS:
            p=Path(tmp)/f"{week}.zip";inspect(week,p,fetch(week,p));p.unlink()
if __name__=="__main__":main()
