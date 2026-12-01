"""Retrieve public IPE delivery metadata, not document contents."""
import csv,io,json,zipfile,hashlib,re,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"material-transmission"))
from acquire import fetch,norm
ROOT="https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/IPE/"
IDS={"00000000000191":("BBAS3","1023"),"60872504000123":("ITUB4","19348"),"33000167000101":("PETR4","9512"),"10629105000168":("PRIO3","22187")}
def main():
    raw,meta=fetch(ROOT+"META/meta_ipe_cia_aberta.txt",100_000)
    print("DICTIONARY "+json.dumps({"receipt":meta,"text":raw.decode("latin1")},ensure_ascii=False),flush=True)
    for y in (2022,2023):
        u=ROOT+f"DADOS/ipe_cia_aberta_{y}.zip";raw,rec=fetch(u,15_000_000)
        z=zipfile.ZipFile(io.BytesIO(raw));name=f"ipe_cia_aberta_{y}.csv"
        if z.getinfo(name).file_size>60_000_000:raise ValueError("Member bound")
        data=z.read(name);dr=csv.DictReader(io.StringIO(data.decode("latin1")),delimiter=";")
        print("IPE_FIELDS "+json.dumps(dr.fieldnames),flush=True)
        if not {"CNPJ_Companhia","Codigo_CVM","Data_Entrega","Data_Referencia","Categoria","Tipo","Especie","Assunto","Versao","Link_Download"}<=set(dr.fieldnames):raise ValueError("Inspect exact IPE schema")
        rows=[];counts=Counter()
        for a in dr:
            t=IDS.get(re.sub(r"\D","",a["CNPJ_Companhia"]))
            if not t:continue
            if a["Codigo_CVM"].lstrip("0")!=t[1]:raise ValueError("CVM mismatch")
            counts[t[0]]+=1
            rows.append({"ticker":t[0],**{k:a[k] for k in ("Data_Entrega","Data_Referencia","Categoria","Tipo","Especie","Assunto","Versao","Link_Download")}})
        print("IPE_RESULT "+json.dumps({"year":y,"receipt":dict(rec,member=name,member_sha256=hashlib.sha256(data).hexdigest(),fields=dr.fieldnames),"counts":dict(counts),"rows":rows},ensure_ascii=False,sort_keys=True),flush=True)
if __name__=="__main__":main()
