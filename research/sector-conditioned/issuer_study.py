"""Acquire the exact four issuers and filing reference/receipt metadata."""
import csv,io,zipfile,json,sys,re,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"material-transmission"))
from acquire import fetch,norm,num
IDS={"00000000000191":("BBAS3","1023"),"60872504000123":("ITUB4","19348"),"33000167000101":("PETR4","9512"),"10629105000168":("PRIO3","22187")}
def identity(row):
    z=IDS.get(re.sub(r"\D","",row["CNPJ_CIA"]))
    if not z:return None
    if "CD_CVM" in row and row["CD_CVM"].lstrip("0")!=z[1]:raise ValueError("CVM identity mismatch")
    return z[0]
def acquire(kind,y):
    url=f"https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/{kind.upper()}/DADOS/{kind}_cia_aberta_{y}.zip"
    raw,rec=fetch(url);z=zipfile.ZipFile(io.BytesIO(raw));selected=[];files={}
    for name in (f"{kind}_cia_aberta_DRE_con_{y}.csv",f"{kind}_cia_aberta_{y}.csv"):
        member=z.getinfo(name)
        if member.file_size>400_000_000:raise ValueError("Member bound")
        dat=z.read(member);dr=csv.DictReader(io.StringIO(dat.decode("latin1")),delimiter=";")
        files[name]={"sha256":hashlib.sha256(dat).hexdigest(),"fields":dr.fieldnames}
        if "CNPJ_CIA" not in dr.fieldnames or "DT_REFER" not in dr.fieldnames or "VERSAO" not in dr.fieldnames:raise ValueError("Unknown schema")
        for row in dr:
            t=identity(row)
            if not t or not row["DT_REFER"].startswith(str(y)):continue
            if "_DRE_" not in name:
                fields={k:row[k] for k in ("DT_REFER","VERSAO","DT_RECEB","ID_DOC","LINK_DOC") if k in row}
                selected.append({"type":"filing","ticker":t,**fields})
            elif norm(row["ORDEM_EXERC"])=="ULTIMO":
                code=row["CD_CONTA"];label=row["DS_CONTA"];lab=norm(label)
                if code in ("3.01","3.02","3.03","3.04","3.04.01","3.05","3.07","3.09","3.11","3.11.01","3.11.02") or (t in ("ITUB4","BBAS3") and ("ATRIBUID" in lab or "PROPRIETARIOS" in lab or "PERDA ESPERADA" in lab or "INTERMEDIACAO FINANCEIRA" in lab)):
                    if "CONSOLIDADO" not in norm(row["GRUPO_DFP"]) or norm(row["MOEDA"])!="REAL":raise ValueError("Wrong financial scope")
                    scale={"MIL":1000,"UNIDADE":1}.get(norm(row["ESCALA_MOEDA"]))
                    if not scale:raise ValueError("Unknown scale")
                    selected.append({"type":"account","ticker":t,"ref":row["DT_REFER"],"version":int(row["VERSAO"]),"code":code,"label":label,"start":row["DT_INI_EXERC"],"end":row["DT_FIM_EXERC"],"scale":row["ESCALA_MOEDA"],"value_brl_million":num(row["VL_CONTA"])*scale/1e6})
    return {"receipt":dict(rec,members=files),"selected":selected}
def main():
    with ThreadPoolExecutor(max_workers=4) as pool:
        fs={pool.submit(acquire,k,y):f"{k}_{y}" for y in range(2022,2026) for k in ("dfp","itr")}
        for f in as_completed(fs):
            try:x=f.result()
            except Exception as e:x={"status":"not_evaluable","reason":str(e)[:300]}
            print("ISSUER_RESULT "+json.dumps({"name":fs[f],"result":x},ensure_ascii=False,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
