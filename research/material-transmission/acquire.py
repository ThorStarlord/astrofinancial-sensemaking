"""Acquire public institutional observations; retain source hashes and selected issuer account metadata."""
from collections import defaultdict,Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,date
import csv, io, json, hashlib, math, re, statistics as st, unicodedata, zipfile
from urllib.request import Request,urlopen
from urllib.parse import urlencode
START,END=2019,2025
YEARS=range(START,END+1)
ID={"00000000000191":"BB","33000167000101":"PETR"}
CODES={"20541":"pf_balance","20633":"pf_originations","21084":"pf_delinquency","29037":"debt_income","29034":"debt_service_income","1":"fx_usd_brl"}
ANP="https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/vdpb/vendas-derivados-petroleo-e-etanol/vendas-combustiveis-m3-1990-2025.csv"
SIDRA="https://apisidra.ibge.gov.br/values/t/5932/n1/1/v/6561/p/201901-202504/c11255/93404"
BRENT="https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILBRENTEU&cosd=2019-01-01&coed=2025-12-31"
def norm(s): return " ".join(unicodedata.normalize("NFKD",str(s)).encode("ascii","ignore").decode().upper().split())
def fetch(url,limit=70_000_000):
    with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0 research/0.5"}),timeout=100) as r:
        data=r.read(limit+1)
        if r.status!=200 or len(data)>limit or not data: raise ValueError("Invalid HTTP response")
    return data,{"url":url,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
def num(v):
    x=float(v)
    if not math.isfinite(x): raise ValueError("Nonfinite value")
    return x
def qtag(d): return f"{d.year}Q{(d.month-1)//3+1}"
def monthkeys(): return {f"{y}-{m:02}" for y in YEARS for m in range(1,13)}
def quarterkeys(): return {f"{y}Q{q}" for y in YEARS for q in range(1,5)}
def sgs(code):
    url=f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?"+urlencode({"formato":"json","dataInicial":"01/01/2019","dataFinal":"31/12/2025"})
    raw,receipt=fetch(url,3_000_000); data=json.loads(raw)
    seen=set(); monthly={}; daily=defaultdict(list)
    for r in data:
        if set(r)!={"data","valor"}: raise ValueError("SGS schema changed")
        d=datetime.strptime(r["data"],"%d/%m/%Y").date()
        if not START<=d.year<=END or d in seen: raise ValueError("SGS duplicate/outside")
        seen.add(d); v=num(r["valor"])
        if code=="1": daily[qtag(d)].append(v)
        else:
            m=d.strftime("%Y-%m")
            if m in monthly: raise ValueError("SGS duplicate month")
            monthly[m]=v
    receipt["rows"]=len(data)
    if code=="1":
        if set(daily)!=quarterkeys() or any(len(v)<40 for v in daily.values()): raise ValueError("FX coverage")
        return {"receipt":receipt,"quarterly":{k:st.mean(v) for k,v in sorted(daily.items())},"counts":{k:len(v) for k,v in sorted(daily.items())}}
    if set(monthly)!=monthkeys(): raise ValueError("SGS incomplete month coverage")
    q={}
    for y in YEARS:
        for n in range(1,5):
            vals=[monthly[f"{y}-{m:02}"] for m in range(3*n-2,3*n+1)]
            q[f"{y}Q{n}"]=sum(vals) if code=="20633" else vals[-1]
    return {"receipt":receipt,"quarterly":q}
def sidra():
    raw,rec=fetch(SIDRA,1_000_000); data=json.loads(raw)
    header=data[0]
    print("SIDRA_HEADER "+json.dumps(header,ensure_ascii=False),flush=True)
    q={}
    for row in data[1:]:
        # Require declared variable, national geography and category; locate codes by matched header names.
        if "6561" not in row.values() or "93404" not in row.values(): raise ValueError("SIDRA target mismatch")
        if not any("DESPESA DE CONSUMO DAS FAMILIAS"==norm(v) for v in row.values()): raise ValueError("SIDRA category mismatch")
        period=[str(v) for v in row.values() if re.fullmatch(r"20(19|2[0-5])0[1-4]",str(v))]
        if len(period)!=1: raise ValueError("SIDRA period ambiguous")
        k=period[0][:4]+"Q"+period[0][-1]
        if k in q: raise ValueError("SIDRA duplicate")
        q[k]=num(row["V"].replace(",","."))
    if set(q)!=quarterkeys(): raise ValueError("SIDRA coverage")
    return {"receipt":dict(rec,rows=len(q),header=header),"quarterly":dict(sorted(q.items()))}
def brent():
    raw,rec=fetch(BRENT,2_000_000)
    dr=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))); datecol=dr.fieldnames[0]
    if dr.fieldnames[1:]!=["DCOILBRENTEU"]: raise ValueError("Brent schema")
    q=defaultdict(list); seen=set(); missing=0
    for r in dr:
        d=date.fromisoformat(r[datecol])
        if d in seen or not START<=d.year<=END: raise ValueError("Brent dates")
        seen.add(d)
        if r["DCOILBRENTEU"] in ("","."): missing+=1;continue
        q[qtag(d)].append(num(r["DCOILBRENTEU"]))
    if set(q)!=quarterkeys() or any(len(x)<40 for x in q.values()): raise ValueError("Brent coverage")
    return {"receipt":dict(rec,rows=len(seen),missing=missing),"quarterly":{k:st.mean(v) for k,v in sorted(q.items())},"counts":{k:len(v) for k,v in sorted(q.items())}}
def anp():
    raw,rec=fetch(ANP,15_000_000); reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")),delimiter=";")
    fields={norm(x):x for x in reader.fieldnames}
    if not {"ANO","MES","UNIDADE DA FEDERACAO","PRODUTO","VENDAS"}<=set(fields): raise ValueError("ANP schema")
    products={"GASOLINA C":"gasoline","ETANOL HIDRATADO":"ethanol","OLEO DIESEL":"diesel"}
    months={k:i for i,k in enumerate("JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split(),1)}
    rows=defaultdict(dict); seen=0
    for r in reader:
        y=int(r[fields["ANO"]])
        if y not in YEARS: continue
        p=norm(r[fields["PRODUTO"]])
        if p not in products: continue
        m=months[norm(r[fields["MES"]])]; state=norm(r[fields["UNIDADE DA FEDERACAO"]])
        k=(products[p],f"{y}-{m:02}")
        if not state or state in rows[k]: raise ValueError("ANP state duplicate")
        v=num(r[fields["VENDAS"]].replace(".","").replace(",","."))
        if v<0: raise ValueError("Negative fuel volume")
        rows[k][state]=v;seen+=1
    if len(rows)!=3*84 or any(len(v)!=27 for v in rows.values()): raise ValueError("ANP incomplete state-month coverage "+str(Counter(len(v) for v in rows.values())))
    states={frozenset(v) for v in rows.values()}
    if len(states)!=1: raise ValueError("ANP state identity drift")
    q=defaultdict(dict)
    for p in products.values():
        for y in YEARS:
            for n in range(1,5):
                q[p][f"{y}Q{n}"]=sum(sum(rows[p,f"{y}-{m:02}"].values()) for m in range(n*3-2,n*3+1))
    q["gasoline_ethanol"]={k:q["gasoline"][k]+q["ethanol"][k] for k in q["gasoline"]}
    return {"receipt":dict(rec,rows=seen,units="m3",states=27),"quarterly":dict(q)}
def cvm(kind,y):
    url=f"https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/{kind.upper()}/DADOS/{kind}_cia_aberta_{y}.zip"
    raw,rec=fetch(url); z=zipfile.ZipFile(io.BytesIO(raw))
    out={}; meta={}
    for typ in ("DRE","BPA"):
        name=f"{kind}_cia_aberta_{typ}_con_{y}.csv"
        f=z.getinfo(name)
        if f.file_size>450_000_000: raise ValueError("CVM member too large")
        data=z.read(f); dr=csv.DictReader(io.StringIO(data.decode("latin1")),delimiter=";")
        need={"CNPJ_CIA","DT_REFER","VERSAO","DENOM_CIA","CD_CVM","GRUPO_DFP","MOEDA","ESCALA_MOEDA","ORDEM_EXERC","DT_FIM_EXERC","CD_CONTA","DS_CONTA","VL_CONTA"}
        if not need<=set(dr.fieldnames): raise ValueError("CVM schema "+name)
        candidates=defaultdict(list)
        for r in dr:
            issuer=ID.get(re.sub(r"\D","",r["CNPJ_CIA"]))
            if not issuer or norm(r["ORDEM_EXERC"])!="ULTIMO": continue
            if r["CD_CVM"].lstrip("0")!=("1023" if issuer=="BB" else "9512"): raise ValueError("Issuer code mismatch")
            if "CONSOLIDADO" not in norm(r["GRUPO_DFP"]): raise ValueError("Scope mismatch")
            ref=r["DT_REFER"]
            if not ref.startswith(str(y)+"-"): continue
            candidates[(issuer,ref)].append(r)
        output=[]
        for (issuer,ref),records in sorted(candidates.items()):
            ver=max(int(r["VERSAO"]) for r in records)
            rows=[r for r in records if int(r["VERSAO"])==ver]
            seen=set()
            for r in rows:
                code,desc=r["CD_CONTA"],r["DS_CONTA"]; lab=norm(desc)
                # Top-level and specifically named credit/impairment accounts; retain metadata.
                selected=(typ=="DRE" and (code in {"3.01","3.03","3.11","3.11.01"} or (issuer=="BB" and any(x in lab for x in ("OPERACOES DE CREDITO","PERDAS ESPERADAS","PROVISAO PARA","PERDAS POR REDUCAO"))))) or (typ=="BPA" and issuer=="BB" and any(x in lab for x in ("OPERACOES DE CREDITO","CARTEIRA DE CREDITO","PERDAS ESPERADAS")))
                if not selected: continue
                if norm(r["MOEDA"])!="REAL": raise ValueError("Currency mismatch")
                scale={"MIL":1000,"UNIDADE":1}.get(norm(r["ESCALA_MOEDA"]))
                if scale is None: raise ValueError("Unknown monetary scale")
                item={"issuer":issuer,"ref":ref,"version":ver,"code":code,"label":desc,"start":r.get("DT_INI_EXERC") or None,"end":r["DT_FIM_EXERC"],"scale":r["ESCALA_MOEDA"],"value_brl_million":num(r["VL_CONTA"])*scale/1_000_000}
                key=(code,item["start"],item["end"])
                if key in seen: raise ValueError("Duplicate CVM account period")
                seen.add(key);output.append(item)
        out[typ]=output;meta[typ]={"member":name,"sha256":hashlib.sha256(data).hexdigest(),"rows_selected":len(output)}
    if not out["DRE"]: raise ValueError("No issuer records")
    return {"receipt":dict(rec,members=meta),"accounts":out}
def main():
    tasks={v:(sgs,(k,)) for k,v in CODES.items()}
    tasks.update({"consumption":(sidra,()),"brent":(brent,()),"fuel":(anp,())})
    tasks.update({f"{kind}_{y}":(cvm,(kind,y)) for y in YEARS for kind in ("dfp","itr")})
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures={pool.submit(fn,*args):name for name,(fn,args) in tasks.items()}
        for f in as_completed(futures):
            name=futures[f]
            try: result=f.result()
            except Exception as e: result={"status":"not_evaluable","reason":str(e)[:350],"error_type":type(e).__name__}
            print("DATA_RESULT "+json.dumps({"name":name,"result":result},sort_keys=True,ensure_ascii=False,allow_nan=False),flush=True)
if __name__=="__main__": main()
