"""Inspect licensed replication archive without running third-party code or exposing response records."""
import hashlib, io, json, pathlib, zipfile
from urllib.request import Request, urlopen
URL = "https://zenodo.org/records/15311300/files/narratives_replication.zip?download=1"
MD5 = "e132c04abad62809984d6065b735f696"
def acquire():
    with urlopen(Request(URL, headers={"User-Agent":"AstrofinancialSensemakingResearch/0.5"}), timeout=120) as response:
        raw=response.read(80_000_001)
        if response.status!=200 or len(raw)>80_000_000: raise ValueError("Invalid response")
    if hashlib.md5(raw).hexdigest()!=MD5: raise ValueError("Published archive digest mismatch")
    z=zipfile.ZipFile(io.BytesIO(raw))
    if len(z.infolist())>3000 or sum(x.file_size for x in z.infolist())>800_000_000: raise ValueError("Archive bounds")
    return z, {"url":URL,"md5":MD5,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
def main():
    z, receipt=acquire()
    print("ARCHIVE "+json.dumps(receipt),flush=True)
    for f in z.infolist():
        if f.is_dir(): continue
        print("MEMBER "+json.dumps({"name":f.filename,"bytes":f.file_size}),flush=True)
        low=f.filename.lower()
        if f.file_size<150000 and (low.endswith(".do") or low.endswith(".r") or ("readme" in low and low.endswith((".md",".txt")))):
            body=z.read(f).decode("utf-8",errors="replace")
            # Only author source text, not participant observations. Show relevant lines for the
            # factorial and first narrative experiment, with source file and line numbers.
            lines=body.splitlines()
            selected=set()
            for i,line in enumerate(lines):
                if any(k in line.lower() for k in ("table 4","table 6","experiment 1","experiment 3","energy crisis","government spending","pent-up","regress","reg ","reghdfe","use ","read_dta","read_csv","winsor","treatment","interaction","factorial")):
                    selected.update(range(max(0,i-1),min(len(lines),i+2)))
            if len(selected)>150: selected=set(sorted(selected)[:150])
            if selected: print("SOURCE_CODE "+json.dumps({"name":f.filename,"lines":[[i+1,lines[i][:500]] for i in sorted(selected)]}),flush=True)
if __name__=="__main__": main()
