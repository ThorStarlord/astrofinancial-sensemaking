"""Recover a dated issuer/security candidate catalog from CVM's public FCA data.

Only corporate identity, filing provenance and dates are retained. No addresses,
contacts, personal identifiers, market prices, or raw archives are published.
"""
import csv
import hashlib
import io
import json
import re
import sys
import unicodedata
import zipfile
from collections import defaultdict, Counter
from datetime import date
from urllib.request import Request, urlopen

AS_OF="2026-11-30"
UNIVERSE_SOURCE="https://arquivos.b3.com.br/bdi/download/bdi/2026-11-19/BDI_02_20261119.pdf"
# Manually transcribed from B3 daily bulletin no. 221 pp. 1-2, IBOV only.
TICKERS="""ABEV3 ALOS3 ASAI3 AURE3 AXIA3 AZZA3 B3SA3 BBAS3 BBDC3 BBDC4 BBSE3 BEEF3 BPAC11 BRAP4 BRAV3 CEAB3 CMIG4 CMIN3 COGN3 CPFE3 CPLE3 CSAN3 CSMG3 CSNA3 CURY3 CXSE3 CYRE3 DIRR3 EGIE3 EMBJ3 ENEV3 ENGI11 EQTL3 FLRY3 GGBR4 GOAU4 HAPV3 HYPE3 IGTI11 ISAE4 ITSA4 ITUB4 KLBN11 LREN3 MBRF3 MGLU3 MOTV3 MRVE3 MULT3 NATU3 PETR3 PETR4 POMO4 PRIO3 PSSA3 RADL3 RAIL3 RDOR3 RENT3 SANB11 SBSP3 SMFT3 SUZB3 TAEE11 TEND3 TIMS3 TOTS3 UGPA3 USIM5 VALE3 VAMO3 VBBR3 VIVA3 VIVT3 WEGE3 YDUQ3""".split()
ROOT="https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FCA/DADOS/"
KEY=("CNPJ_Companhia","Data_Referencia","Versao","ID_Documento")
GENERAL=("Nome_Empresarial","Data_Constituicao","Codigo_CVM","Data_Registro_CVM","Situacao_Registro_CVM","Categoria_Registro_CVM","Setor_Atividade","Especie_Controle_Acionario")
SECURITY=("Codigo_Negociacao","Valor_Mobiliario","Mercado","Entidade_Administradora","Sigla_Entidade_Administradora","Data_Inicio_Negociacao","Data_Fim_Negociacao","Data_Inicio_Listagem","Data_Fim_Listagem")

def norm(s):
    return unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode().upper().strip()

def valid_date(s):
    if not s: return None
    try: d=date.fromisoformat(s[:10])
    except (ValueError,TypeError): return None
    return d.isoformat() if d.isoformat()<=AS_OF else None

def key(row):
    return tuple(row.get(k,"").strip() for k in KEY)

def order(k):
    return (k[1],int(k[2]),int(k[3]))

def latest_rows():
    general={}; securities=defaultdict(list); sources=[]; malformed=Counter()
    for year in (2025,2026):
        name=f"fca_cia_aberta_{year}.zip"; url=ROOT+name
        with urlopen(Request(url,headers={"User-Agent":"AstrofinancialSensemakingResearch/1.0"}),timeout=40) as response:
            raw=response.read(70_000_001)
        if len(raw)>70_000_000: raise ValueError("Archive exceeds bounded limit")
        receipt={"year":year,"url":url,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"members":{}}
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for suffix,fields in (("geral",GENERAL),("valor_mobiliario",SECURITY)):
                filename=f"fca_cia_aberta_{suffix}_{year}.csv"
                members=[n for n in z.namelist() if n.rsplit("/",1)[-1]==filename]
                if len(members)!=1: raise ValueError(f"Missing/ambiguous {filename}")
                info=z.getinfo(members[0])
                if info.file_size>120_000_000: raise ValueError("Member too large")
                # Parse only the two corporate fields tables, never contact/CPF members.
                reader=csv.DictReader(io.StringIO(z.read(info).decode("latin-1")),delimiter=";")
                required=set(KEY)|set(fields)
                if not required<=set(reader.fieldnames or []):
                    raise ValueError(f"Missing columns {filename}: {sorted(required-set(reader.fieldnames or []))}; observed={reader.fieldnames}")
                receipt["members"][suffix]={"bytes":info.file_size,"rows":0}
                for row in reader:
                    receipt["members"][suffix]["rows"]+=1
                    if None in row or any(row.get(f) is None for f in required):
                        malformed[suffix]+=1; continue
                    k=key(row)
                    if not k[0] or not valid_date(k[1]) or not k[2].isdigit() or not k[3].isdigit():
                        malformed[suffix]+=1;continue
                    rec={f:row[f].strip() for f in fields}
                    if suffix=="geral":
                        if k in general and general[k]!=rec:
                            raise ValueError(f"Conflicting duplicate general filing {k[3]}")
                        general[k]=rec
                    else:
                        securities[k].append(rec)
        sources.append(receipt)
    latest={}
    for k in general:
        if k[0] not in latest or order(k)>order(latest[k[0]]):
            latest[k[0]]=k
    return general,securities,latest,sources,malformed

def main():
    assert len(TICKERS)==len(set(TICKERS))==76
    general,securities,latest,sources,malformed=latest_rows()
    candidates=defaultdict(list); market_values=Counter(); rejected=Counter()
    for cnpj,k in latest.items():
        g=general[k]
        if norm(g["Situacao_Registro_CVM"])!="ATIVO":
            rejected["inactive_registration"]+=1;continue
        for s in securities.get(k,[]):
            ticker=s["Codigo_Negociacao"].upper()
            if not re.fullmatch(r"[A-Z0-9]{4}[0-9]{1,2}",ticker): continue
            market=norm(s["Mercado"])
            exchange=norm(s["Entidade_Administradora"]+" "+s["Sigla_Entidade_Administradora"])
            if ticker in TICKERS: market_values[(market,exchange)]+=1
            if "BOLSA" not in market or not any(x in exchange for x in ("B3","BOVESPA","BM&F")):
                rejected["non_b3_or_unidentified_market"]+=1;continue
            end=s["Data_Fim_Negociacao"]
            if end and end[:10]<=AS_OF:
                rejected["ended_trading"]+=1;continue
            start=s["Data_Inicio_Negociacao"]
            if start and start[:10]>AS_OF:
                rejected["future_trading"]+=1;continue
            rec={"ticker":ticker,"cnpj":cnpj,"issuer":g["Nome_Empresarial"],"cvm_code":g["Codigo_CVM"],
                 "filing_id":k[3],"filing_reference":k[1],"filing_version":int(k[2]),
                 "constitution":valid_date(g["Data_Constituicao"]),"cvm_registration":valid_date(g["Data_Registro_CVM"]),
                 "declared_trading_start":valid_date(start),"declared_listing_start":valid_date(s["Data_Inicio_Listagem"]),
                 "security_type":s["Valor_Mobiliario"],"sector":g["Setor_Atividade"],"declared_control":g["Especie_Controle_Acionario"],
                 "market":s["Mercado"],"exchange":s["Entidade_Administradora"]}
            if rec not in candidates[ticker]: candidates[ticker].append(rec)
    selected=[]; unresolved={}
    for ticker in sorted(TICKERS):
        c=candidates.get(ticker,[])
        if len(c)==1: selected.append(c[0])
        else: unresolved[ticker]=[{"cnpj":x["cnpj"],"issuer":x["issuer"],"filing_id":x["filing_id"],"start":x["declared_trading_start"]} for x in c]
    broad=[c[0] for c in candidates.values() if len(c)==1]
    summary={"as_of":AS_OF,"universe_source":UNIVERSE_SOURCE,"cvm_source":"https://dados.cvm.gov.br/dataset/cia_aberta-doc-fca","license":"ODbL 1.0",
             "archives":sources,"latest_issuer_filings":len(latest),"malformed_rows":dict(malformed),
             "observed_ibov_market_labels":[[a,b,n] for (a,b),n in market_values.items()],
             "excluded":dict(rejected),"ibov_tickers":len(TICKERS),"matched":len(selected),
             "matched_issuers":len({r["cnpj"] for r in selected}),"constitution_available":sum(bool(r["constitution"]) for r in selected),
             "declared_trading_date_available":sum(bool(r["declared_trading_start"]) for r in selected),
             "unresolved":unresolved,"broader_unambiguous_fca_b3_candidates":len(broad),
             "broader_candidate_issuers":len({r["cnpj"] for r in broad}),
             "limits":["Latest forms by reference date/version/document ID, not first-trade proof or historical membership.",
                       "B3 bulletin universe is manually transcribed, no automated B3 scraping.",
                       "Broader CVM inventory is candidate-only; exact listing and stock classification not independently confirmed.",
                       "Only selected corporate fields retained; source archives not redistributed."]}
    print("CATALOG_SUMMARY "+json.dumps(summary,ensure_ascii=True,separators=(",",":")))
    for row in selected:
        print("CATALOG_ROW "+json.dumps(row,ensure_ascii=True,separators=(",",":")))
    if len(sys.argv)>1:
        with open(sys.argv[1],"w",encoding="utf-8") as f: json.dump({"summary":summary,"rows":selected},f,ensure_ascii=False,indent=2)

if __name__=="__main__": main()
