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
        # Only codebook-like worksheets, not response rows. Filter relevant variable names.
        if any(k in s.title.lower() for k in ("codebook","dictionary","variable","layout","description")):
            for row in s.values:
                if any(isinstance(x,str) and any(k in x.lower() for k in ("qsp3","qsp4","qsp15","k2e","userid","date","weight","panel","purchase","identifier")) for x in row):
                    print("CODEBOOK "+json.dumps([str(x)[:500] for x in row if x is not None]),flush=True)
if __name__=="__main__":main()
