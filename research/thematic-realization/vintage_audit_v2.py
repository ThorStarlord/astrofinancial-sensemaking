"""Audit original-vintage coverage, not financial magnitudes, in sampled CVM archives."""
import csv, io, json, re, hashlib, zipfile
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"material-transmission"))
from acquire import fetch,norm
IDS={"00000000000191":("BBAS3","1023"),"60872504000123":("ITUB4","19348"),"33000167000101":("PETR4","9512"),"10629105000168":("PRIO3","22187")}
JOBS=[("itr",y) for y in (2011,2015,2020,2025)]+[("dfp",y) for y in (2010,2011,2015,2020,2025)]
def identity(row):
    a=IDS.get(re.sub(r"\D","",row["CNPJ_CIA"]))
    if a and "CD_CVM" in row and row["CD_CVM"].lstrip("0")!=a[1]:raise ValueError("CVM code mismatch")
    return a[0] if a else None
def refs(kind,y):
    return [f"{y}-{m}" for m in ("03-31","06-30","09-30")] if kind=="itr" else [f"{y}-12-31"]
def match_caption(t,code,caption):
    n=norm(caption)
    if code=="3.01" and ("RECEITA" in n):return "revenue"
    if code=="3.03" and ("BRUTO" in n):return "gross"
    if code in (("3.09.01","3.11.01") if t=="BBAS3" else ("3.09.01",) if t=="ITUB4" else ("3.11.01",)) and ("CONTROLADOR" in n or "PROPRIETARIO" in n or "ATRIBUID" in n):return "attributable"
def archive(kind,y):
    url=f"https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/{kind.upper()}/DADOS/{kind}_cia_aberta_{y}.zip"
    raw,rec=fetch(url);records=defaultdict(set);accounts=defaultdict(set);captions=defaultdict(set);meta={};presence=defaultdict(set);raw_matches=defaultdict(int);bb_codes=defaultdict(set)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for name in (f"{kind}_cia_aberta_{y}.csv",f"{kind}_cia_aberta_DRE_con_{y}.csv",f"{kind}_cia_aberta_DRE_ind_{y}.csv"):
            info=z.getinfo(name)
            if info.file_size>400_000_000:raise ValueError("member bound")
            dat=z.read(info);dr=csv.DictReader(io.StringIO(dat.decode("latin1")),delimiter=";")
            meta[name]={"sha256":hashlib.sha256(dat).hexdigest(),"fields":dr.fieldnames}
            for r in dr:
                t=identity(r)
                if t is None or r["DT_REFER"] not in refs(kind,y):continue
                ref=r["DT_REFER"];v=int(r["VERSAO"])
                if "_DRE_" not in name:
                    received=date.fromisoformat(r["DT_RECEB"][:10]).isoformat()
                    records[t,ref].add((v,received,r.get("ID_DOC","")))
                    continue
                if norm(r["ORDEM_EXERC"])!="ULTIMO":continue
                presence[t,ref,"individual" if "_ind_" in name else "consolidated"].add(v)
                if "_ind_" in name:continue
                code=r["CD_CONTA"];lab=r["DS_CONTA"];m=match_caption(t,code,lab)
                if code in ("3.01","3.03","3.09.01","3.11.01"):
                    captions[t,code].add(lab)
                if not m:continue
                end=r["DT_FIM_EXERC"];start=r["DT_INI_EXERC"]
                if end!=ref:continue
                direct=f"{y}-{ {'03':'01','06':'04','09':'07','12':'01'}[ref[5:7]] }-01"
                if start not in (direct,f"{y}-01-01"):continue
                if norm(r["MOEDA"])!="REAL" or norm(r["ESCALA_MOEDA"]) not in ("MIL","UNIDADE") or "CONSOLIDADO" not in norm(r["GRUPO_DFP"]):continue
                accounts[t,ref,v].add((m,start,lab,r["ESCALA_MOEDA"]))
                raw_matches[t,ref,v,m,start]+=1
                if t=="BBAS3" and m=="attributable":bb_codes[ref,v,start].add(code)
    results=[]
    for t,_ in IDS.values():
        for ref in refs(kind,y):
            direct=f"{y}-{ {'03':'01','06':'04','09':'07','12':'01'}[ref[5:7]] }-01"
            r=sorted(records[t,ref],key=lambda x:(x[1],x[0],x[2]))
            first=r[0][1] if r else None;vs=sorted({x[0] for x in r});v1=[x for x in r if x[0]==1]
            out={"ticker":t,"ref":ref,"filing_versions":vs,"first_receipt":first,"v1_receipts":sorted({x[1] for x in v1}),"v1_on_first":bool(v1 and first==v1[0][1]),"first_date_versions":sorted({x[0] for x in r if x[1]==first}),"receipt_count":len(r),"versions_with_accounts":sorted({v for tt,rr,v in accounts if tt==t and rr==ref})}
            for version,label in ((1,"v1"),(max(vs) if vs else 0,"latest")):
                rows=accounts.get((t,ref,version),set())
                out[label+"_direct"]={k:raw_matches[t,ref,version,k,direct] for k in ("revenue","gross","attributable")}
                out[label+"_ytd"]={k:raw_matches[t,ref,version,k,f"{y}-01-01"] for k in ("revenue","gross","attributable")}
            out["consolidated_versions_any_last_exercise"]=sorted(presence[t,ref,"consolidated"])
            out["individual_versions_any_last_exercise"]=sorted(presence[t,ref,"individual"])
            out["bb_attributable_codes"]=[[v,st,sorted(c)] for (rr,v,st),c in sorted(bb_codes.items()) if t=="BBAS3" and rr==ref]
            out["receipts_by_version"]=[[v,dt] for v,dt,_ in r]
            results.append(out)
    return {"receipt":dict(rec,members=meta),"results":results,"captions":[[t,k,sorted(x)] for (t,k),x in sorted(captions.items())]}
def main():
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs={pool.submit(archive,k,y):f"{k}_{y}" for k,y in JOBS}
        for f in as_completed(jobs):
            try:r=f.result()
            except Exception as e:r={"error":type(e).__name__+": "+str(e)[:200]}
            print("VINTAGE_AUDIT "+json.dumps({"archive":jobs[f],"result":r},sort_keys=True,separators=(",",":"),ensure_ascii=True),flush=True)
if __name__=="__main__":main()
