"""Public-use panel source inspection. Never print respondent records."""
import hashlib, io, json, zipfile
from urllib.request import Request,urlopen
import openpyxl
URL="https://www.newyorkfed.org/medialibrary/media/research/microeconomics/interactive/downloads/sce-household-spending-microdata.xlsx"
ATTRIBUTION="Source: Survey of Consumer Expectations, ©2013-2020 Federal Reserve Bank of New York. The SCE data are available without charge at https://www.newyorkfed.org/microeconomics/sce and may be used subject to license terms posted there. The New York Fed disclaims any responsibility for this analysis and interpretation of Survey of Consumer Expectations data."
def acquire():
    with urlopen(Request(URL,headers={"User-Agent":"AstrofinancialSensemakingResearch/0.5"}),timeout=90) as response:
        raw=response.read(100_000_001)
        if response.status!=200 or len(raw)>100_000_000: raise ValueError("Source size/status")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if sum(x.file_size for x in z.infolist())>900_000_000: raise ValueError("Archive bounds")
    return raw,{"url":URL,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"attribution":ATTRIBUTION}
def main():
    raw,rec=acquire()
    print("SOURCE "+json.dumps(rec),flush=True)
    w=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    for s in w:
        header=next(s.values,())
        print("SHEET "+json.dumps({"sheet":s.title,"rows":s.max_row,"cols":s.max_column,"header":[str(x)[:200] for x in header]}),flush=True)
        for i,row in enumerate(s.iter_rows(min_row=1,max_row=12,values_only=True),1):
            names=[str(x).strip() if x is not None else "" for x in row]
            if any("qsp3" in x.lower() for x in names) and any("qsp4" in x.lower() for x in names):
                print("FIELDS "+json.dumps({"row":i,"names":names}),flush=True)
                # Aggregate encoding counts only for questionnaire variables (not IDs or raw answers).
                from collections import Counter
                cols={j:x for j,x in enumerate(names) if any(k in x.lower() for k in ("qsp3","qsp4","qsp15","k2e")) and not any(k in x.lower() for k in ("text","other"))}
                counts={j:Counter() for j in cols}
                for record in s.iter_rows(min_row=i+1,values_only=True):
                    for j in cols:
                        v=record[j]
                        if v is None: key="missing"
                        elif isinstance(v,(int,float)): key=str(v) if v in (0,1,2,3,4,5,6,7,8,9,25,50,75,100,-1,-9,-99,999) else ("numeric_0_to_100" if 0<=v<=100 else "numeric_outside")
                        elif isinstance(v,str) and v.strip().lower() in ("yes","no","true","false","na","n/a",".",""): key=v.strip().lower()
                        else: key="other_string_or_type"
                        counts[j][key]+=1
                print("ENCODING "+json.dumps({cols[j]:dict(v) for j,v in counts.items()}),flush=True)
                break
        # Only codebook-like worksheets, not response rows. Filter relevant variable names.
        if any(k in s.title.lower() for k in ("codebook","dictionary","variable","layout","description")):
            for row in s.values:
                if any(isinstance(x,str) and any(k in x.lower() for k in ("qsp3","qsp4","qsp15","k2e","userid","date","weight","panel","purchase","identifier")) for x in row):
                    print("CODEBOOK "+json.dumps([str(x)[:500] for x in row if x is not None]),flush=True)
if __name__=="__main__":main()
