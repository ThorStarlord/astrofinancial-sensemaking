"""Audit the wider CVM-declared Brazilian listed equity candidates; never scrape B3.

Reuses the prior FCA latest-form join, independently joins the daily CVM register,
and retains corporate fields only. Not an authoritative live exchange instrument list.
"""
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"corporate-natal-resonance"))
import recover_cvm_atlas as fca

CAD="https://dados.cvm.gov.br/dados/CIA_ABERTA/CAD/DADOS/cad_cia_aberta.csv"
AS_OF=fca.AS_OF
N=fca.norm
KEY_TYPES={"ACOES ORDINARIAS":"ordinary","ACOES PREFERENCIAIS":"preferred","UNITS":"unit"}

def digits(x): return re.sub(r"\D","",x or "")
def category(x): return N(x) in {"A","CATEGORIA A"}
def valid(s): return fca.valid_date(s)
def read_register():
    with urlopen(Request(CAD,headers={"User-Agent":"AstrofinancialSensemakingResearch/1.0"}),timeout=35) as response:
        raw=response.read(5_000_001); modified=response.headers.get("Last-Modified")
    if len(raw)>5_000_000: raise ValueError("Register too large")
    reader=csv.DictReader(io.StringIO(raw.decode("latin-1")),delimiter=";")
    needed={"CNPJ_CIA","CD_CVM","SIT","CATEG_REG","DT_CONST","DT_CANCEL"}
    if not needed<=set(reader.fieldnames or []): raise ValueError("CVM register schema: "+str(reader.fieldnames))
    rows={};ambiguous=set();invalid=0;duplicates=0;total=0
    for row in reader:
        total+=1
        c=digits(row["CNPJ_CIA"]);code=row["CD_CVM"].strip()
        if len(c)!=14 or not code.isdigit():
            invalid+=1;continue
        key=(c,int(code));record={k:row[k].strip() for k in needed}
        if key in rows:
            duplicates+=1
            if rows[key]!=record: ambiguous.add(key)
        else: rows[key]=record
    for key in ambiguous: rows.pop(key)
    return rows,{"url":CAD,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"last_modified":modified,
                 "input_rows":total,"unique_cnpj_code_pairs":len(rows),"invalid_keys":invalid,
                 "duplicate_pair_rows":duplicates,"ambiguous_pairs":len(ambiguous)}

def main():
    gen,sec,latest,sources,malformed=fca.latest_rows()
    cad,cad_receipt=read_register()
    groups=defaultdict(list); initial_reject=Counter()
    for cnpj,k in latest.items():
        g=gen[k]
        if N(g["Situacao_Registro_CVM"])!="ATIVO":
            initial_reject["inactive_fca_issuer"]+=1;continue
        for s in sec.get(k,[]):
            ticker=s["Codigo_Negociacao"].upper()
            if not re.fullmatch(r"[A-Z0-9]{4}[0-9]{1,2}",ticker): continue
            market=N(s["Mercado"]); exchange=N(s["Entidade_Administradora"]+" "+s["Sigla_Entidade_Administradora"])
            if "BOLSA" not in market or not any(x in exchange for x in ("B3","BOVESPA","BM&F")):
                initial_reject["non_b3_or_unidentified_market"]+=1;continue
            if s["Data_Fim_Negociacao"] and s["Data_Fim_Negociacao"][:10]<=AS_OF:
                initial_reject["ended_trading"]+=1;continue
            if s["Data_Inicio_Negociacao"] and s["Data_Inicio_Negociacao"][:10]>AS_OF:
                initial_reject["future_trading"]+=1;continue
            row={"ticker":ticker,"cnpj":cnpj,"issuer":g["Nome_Empresarial"],"cvm_code":g["Codigo_CVM"],
                 "filing_id":k[3],"filing_reference":k[1],"filing_version":int(k[2]),"constitution":valid(g["Data_Constituicao"]),
                 "declared_trading_start":valid(s["Data_Inicio_Negociacao"]),"declared_listing_start":valid(s["Data_Inicio_Listagem"]),
                 "declared_listing_end":s["Data_Fim_Listagem"] or None,"declared_trading_end":s["Data_Fim_Negociacao"] or None,
                 "security_type":s["Valor_Mobiliario"],"fca_category":g["Categoria_Registro_CVM"],"sector":g["Setor_Atividade"],
                 "declared_control":g["Especie_Controle_Acionario"]}
            if row not in groups[ticker]: groups[ticker].append(row)
    # Prior dedup used fewer fields. Preserve all collisions explicitly.
    broad=[g[0] for g in groups.values() if len(g)==1]
    types=Counter(x["security_type"] for x in broad); categories=Counter(x["fca_category"] for x in broad)
    qualified=[];excluded=[]; reasons=Counter()
    for x in sorted(broad,key=lambda x:x["ticker"]):
        c=cad.get((digits(x["cnpj"]),int(x["cvm_code"]))) if x["cvm_code"].isdigit() else None; klass=KEY_TYPES.get(N(x["security_type"])); why=[]
        if not klass: why.append("not_explicit_share_or_unit_type")
        if not category(x["fca_category"]): why.append("fca_not_category_a")
        if c is None: why.append("missing_cvm_register")
        else:
            if N(c["SIT"])!="ATIVO": why.append("daily_register_inactive")
            if not category(c["CATEG_REG"]): why.append("daily_register_not_category_a")
            if c["DT_CANCEL"] and c["DT_CANCEL"][:10]<=AS_OF: why.append("daily_register_cancelled")
            if not c["CD_CVM"].isdigit() or not x["cvm_code"].isdigit() or int(c["CD_CVM"])!=int(x["cvm_code"]): why.append("issuer_code_mismatch")
        end=x["declared_listing_end"]
        if end and end[:10]<=AS_OF: why.append("declared_listing_ended")
        if x["constitution"] is None: why.append("no_qualified_constitution_date")
        if why:
            reasons.update(why);excluded.append({"ticker":x["ticker"],"cnpj":x["cnpj"],"type":x["security_type"],"reasons":why});continue
        x["share_class"]=klass
        x["register_constitution"]=valid(c["DT_CONST"])
        x["register_status"]=c["SIT"]
        flags=[]
        if x["register_constitution"]!=x["constitution"]: flags.append("register_constitution_differs")
        d=x["declared_trading_start"]
        if not d: flags.append("missing_reported_trading_date")
        if d and date.fromisoformat(d).weekday()>=5: flags.append("reported_trading_weekend")
        if d and d<x["constitution"]: flags.append("reported_trade_before_constitution")
        if d and d!=x["declared_listing_start"]: flags.append("listing_trading_differ")
        x["flags"]=flags
        qualified.append(x)
    same_dates=Counter(x["declared_trading_start"] for x in qualified if x["declared_trading_start"])
    for x in qualified:
        if same_dates[x["declared_trading_start"]]>1: x["flags"].append("shared_reported_trading_date")
    flag_counts=Counter(f for x in qualified for f in x["flags"])
    missing_index=sorted(set(fca.TICKERS)-{x["ticker"] for x in qualified})
    summary={"as_of":AS_OF,"fca_archives":sources,"register":cad_receipt,"latest_fca_issuers":len(latest),"malformed":dict(malformed),
             "initial_reject":dict(initial_reject),"ambiguous_tickers":{t:len(g) for t,g in groups.items() if len(g)>1},
             "unambiguous_candidates":len(broad),"unambiguous_issuers":len({x["cnpj"] for x in broad}),
             "observed_security_types":dict(types),"observed_fca_categories":dict(categories),
             "qualified_securities":len(qualified),"qualified_issuers":len({x["cnpj"] for x in qualified}),
             "share_classes":dict(Counter(x["share_class"] for x in qualified)),
             "exclusion_reasons":dict(reasons),"flags":dict(flag_counts),"ibovespa_overlap":len(fca.TICKERS)-len(missing_index),
             "ibovespa_missing":missing_index,
             "limits":["CVM daily register plus latest issuer declaration, not independent live B3 listing, suspension, liquidity or historic membership proof.",
                       "Only explicit ordinary/preferred shares or units, no inference from suffix alone. Unit composition not reconstructed.",
                       "Corporate and reported trading dates are candidates; unknown hours. No market outcomes. ODbL CVM-derived data."]}
    output={"summary":summary,"rows":qualified,"excluded":excluded}
    Path(sys.argv[1]).write_text(json.dumps(output,ensure_ascii=False)+"\n",encoding="utf-8")
    print("BROAD_SUMMARY "+json.dumps(summary,ensure_ascii=True,separators=(",",":")),flush=True)
    for x in qualified: print("BROAD_ROW "+json.dumps(x,ensure_ascii=True,separators=(",",":")),flush=True)
    for x in excluded: print("BROAD_EXCLUDED "+json.dumps(x,ensure_ascii=True,separators=(",",":")),flush=True)

if __name__=="__main__": main()
