"""Public ANP measurement study. Retains aggregate observations, never station identifiers."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from hashlib import sha256
import csv
import io
import json
import math
from pathlib import Path
import re
from statistics import mean, median, correlation
import sys
import unicodedata
from urllib.request import Request, urlopen
import zipfile

ROOT="https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/"
SALES=ROOT+"vdpb/vendas-derivados-petroleo-e-etanol/vendas-combustiveis-m3-1990-2025.csv"
PRODUCTION=ROOT+"arquivos-producao-de-biocombustiveis/producao-etanol-anidro-hidratado-m3-2012-2026.csv"
PRICE="https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/arquivos-precos/precos-revenda-e-de-distribuicao-combustiveis/shlp/mensal/mensal-estados-desde-jan2013.xlsx"
ARCHIVES={str(y):ROOT+f"pmqc/pmqc_{y}.zip" for y in (2024,2025)}
ARCHIVES.update({f"2026-{m:02d}":ROOT+f"pmqc/pmqc_2026_{m:02d}.zip" for m in (7,8,9)})
EVENT_MONTHS=[f"{y}-{m:02d}" for y in (2024,2025,2026) for m in (7,8,9)]
MONTHS=[f"{y}-{m:02d}" for y in range(2023,2027) for m in range(1,13) if y<2026 or m<=9]
MON={s:i+1 for i,s in enumerate("JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split())}
UF_NAMES="ACRE|ALAGOAS|AMAPA|AMAZONAS|BAHIA|CEARA|DISTRITO FEDERAL|ESPIRITO SANTO|GOIAS|MARANHAO|MATO GROSSO|MATO GROSSO DO SUL|MINAS GERAIS|PARA|PARAIBA|PARANA|PERNAMBUCO|PIAUI|RIO DE JANEIRO|RIO GRANDE DO NORTE|RIO GRANDE DO SUL|RONDONIA|RORAIMA|SANTA CATARINA|SAO PAULO|SERGIPE|TOCANTINS".split("|")
UF_ABBR="AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
UF=dict(zip(UF_NAMES,UF_ABBR));UF.update({x:x for x in UF_ABBR})
GRADES={"GASOLINA C COMUM":"common","GASOLINA C COMUM ADITIVADA":"additized","GASOLINA C PREMIUM":"premium"}

def norm(s):
    return " ".join("".join(c for c in unicodedata.normalize("NFKD",str(s)) if not unicodedata.combining(c)).upper().strip().split())
def num(s):
    if isinstance(s,(int,float)):v=float(s)
    else:v=float(str(s).strip().replace(",","."))
    if not math.isfinite(v):raise ValueError("nonfinite")
    return v
def get(url):
    with urlopen(Request(url,headers={"User-Agent":"ANP-open-data-research/1.0"}),timeout=90) as r:
        raw=r.read(150_000_001)
        if len(raw)>150_000_000 or r.status!=200:raise ValueError("download limit")
        return raw,{"url":url,"bytes":len(raw),"sha256":sha256(raw).hexdigest()}
def readcsv(raw):
    try:s=raw.decode("utf-8-sig")
    except UnicodeDecodeError:s=raw.decode("cp1252")
    return csv.DictReader(io.StringIO(s),delimiter=";")
def target(m,grade):
    return 25 if grade=="premium" else 27 if m<"2025-08" else 30 if m<"2026-08" else 32
def summarize(records,m,grade):
    # One unique valid sample/ethanol test; descriptive, not a volume weight.
    vals=[x[0] for x in records];n=len(vals)
    if not n:return {"n":0}
    t=target(m,grade)
    return {"n":n,"mean":mean(vals),"median":median(vals),"min":min(vals),"max":max(vals),
      "near_target_1pp":sum(abs(x-t)<=1+1e-9 for x in vals),
      "below_target_minus_1pp":sum(x<t-1-1e-9 for x in vals),
      "above_target_plus_1pp":sum(x>t+1+1e-9 for x in vals),
      "source_nonconforming":sum(c=="NAO" for v,c in records),
      "unknown_source_conformity":sum(c not in ("SIM","NAO") for v,c in records),
      "histogram":dict(sorted(Counter(str(v) for v in vals).items(),key=lambda p:float(p[0])))}

def read_lab(key,url):
    raw,receipt=get(url);records=defaultdict(set);diag=Counter();products=Counter();units=Counter();members=[];all_ids=set();assay_ids=set()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for item in z.infolist():
            name=Path(item.filename).name
            ma=re.search(r"(?i)PMQC_(20\d\d)_(\d\d)\.csv$",name)
            if not ma:continue
            m="-".join(ma.groups())
            if m not in EVENT_MONTHS:continue
            if item.file_size>350_000_000:raise ValueError("uncompressed size")
            b=z.read(item);members.append({"month":m,"name":name,"bytes":len(b),"sha256":sha256(b).hexdigest()})
            rows=readcsv(b);expected={"DataColeta","IdNumeric","Produto","Uf","Ensaio","Resultado","UnidadeEnsaio","Conforme"}
            if not expected<=set(rows.fieldnames or []):raise ValueError("unexpected PMQC schema "+str(rows.fieldnames))
            for r in rows:
                diag["rows_in_selected_csv"]+=1
                product=norm(r["Produto"]);grade=GRADES.get(product)
                if not grade:
                    if "GASOLINA" in product:products[product]+=1
                    continue
                ident=r["IdNumeric"].strip();d=r["DataColeta"][:10]
                if not ident or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",d) or d[:7]!=m:
                    diag["invalid_id_or_date"]+=1;continue
                all_ids.add((m,ident,grade))
                if norm(r["Ensaio"])!="TEOR DE ETANOL":continue
                diag["ethanol_test_rows"]+=1;assay_ids.add((m,ident,grade))
                unit=norm(r["UnidadeEnsaio"]);units[unit]+=1
                if unit not in ("% VOLUME","% V/V","% (V/V)","% VOL","% VOL."):
                    diag["invalid_unit"]+=1;continue
                try:v=num(r["Resultado"])
                except (ValueError,TypeError):diag["nonnumeric_result"]+=1;continue
                uf=UF.get(norm(r["Uf"]));conf=norm(r["Conforme"])
                if not uf or not 0<=v<=100:diag["invalid_uf_or_range"]+=1;continue
                # Same sample can have replicated rows for coordinates; keep distinct outcomes only.
                records[(m,ident)].add((d,grade,uf,v,conf))
                diag["valid_test_rows_before_dedup"]+=1
    wanted=[m for m in EVENT_MONTHS if m.startswith(key)] if len(key)==4 else [key]
    if sorted(x["month"] for x in members)!=wanted:raise ValueError("lab member coverage "+key)
    grouped=defaultdict(list);state=defaultdict(list);daily=defaultdict(list)
    for (m,ident),r in records.items():
        if len(r)!=1:diag["conflicting_sample_ids_excluded"]+=1;continue
        day,g,u,v,c=next(iter(r));grouped[m,g].append((v,c));state[m,g,u].append((v,c));daily[day,g].append((v,c))
    out={}
    for m in wanted:
        grades={}
        for g in GRADES.values():
            rr=grouped[m,g];s=summarize(rr,m,g)
            s["distinct_grade_samples_any_test"]=sum(x[0]==m and x[2]==g for x in all_ids)
            s["distinct_grade_samples_ethanol_test"]=sum(x[0]==m and x[2]==g for x in assay_ids)
            s["states"]={u:{"n":len(v),"mean":mean(x[0] for x in v)} for (mm,gg,u),v in sorted(state.items()) if (mm,gg)==(m,g)}
            # Within month first and second half; no day-by-day small sample output.
            for part,lo,hi in (("days_1_15",1,15),("days_16_end",16,31)):
                ss=[x for (day,gg),v in daily.items() if day[:7]==m and gg==g and lo<=int(day[-2:])<=hi for x in v]
                s[part]={"n":len(ss),"mean":mean(x[0] for x in ss) if ss else None}
            grades[g]=s
        out[m]=grades
    diag["unique_valid_samples"]=sum(v["n"] for grades in out.values() for v in grades.values())
    diag["identical_duplicate_test_rows"]=diag["valid_test_rows_before_dedup"]-sum(map(len,records.values()))
    return {"receipt":receipt,"members":members,"diagnostic":dict(diag),"unrecognized_gasoline_labels":dict(products),"ethanol_test_units":dict(units),"months":out}

def read_volumes(url,production=False):
    raw,receipt=get(url);rows=readcsv(raw);field="PRODUÇÃO" if production else "VENDAS"
    req={"ANO","MÊS","UNIDADE DA FEDERAÇÃO","PRODUTO",field}
    if not req<=set(rows.fieldnames or []):raise ValueError("volume columns "+str(rows.fieldnames))
    wanted={"ANIDRO":"anhydrous","HIDRATADO":"hydrated_production"} if production else {"GASOLINA C":"gasoline","ETANOL HIDRATADO":"hydrated"}
    by=defaultdict(dict);other=Counter()
    for r in rows:
        y=int(r["ANO"]);mon=MON.get(norm(r["MÊS"]));p=wanted.get(norm(r["PRODUTO"]))
        if y<2023 or not mon:continue
        m=f"{y}-{mon:02d}"
        if m not in MONTHS:continue
        if not p:other[norm(r["PRODUTO"])]+=1;continue
        u=norm(r["UNIDADE DA FEDERAÇÃO"])
        if production and u=="BRASILIA":u="DISTRITO FEDERAL"
        uf=UF.get(u)
        if not uf:raise ValueError("unknown UF "+u)
        v=num(r[field]);k=(m,p)
        if uf in by[k]:raise ValueError("duplicate volume key")
        if v<0:raise ValueError("negative")
        by[k][uf]=v
    for m in MONTHS:
        for p in wanted.values():
            if set(by[m,p])!=set(UF_ABBR):raise ValueError(f"incomplete volume {m}/{p}: {len(by[m,p])}")
    return {"receipt":receipt,"other_product_labels":dict(other),"months":{m:{p:sum(by[m,p].values()) for p in wanted.values()} for m in MONTHS},
      "state_month":{m:{u:{p:by[m,p][u] for p in wanted.values()} for u in UF_ABBR} for m in MONTHS} if not production else None}
def read_prices():
    import openpyxl
    raw,receipt=get(PRICE);wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    by={};diagnostics=[]
    for ws in wb:
        rows=ws.iter_rows(values_only=True);header=None
        for i,r in enumerate(rows):
            if i>30:break
            a=[norm(x) if x is not None else "" for x in r]
            # exact public-workbook label aliases only.
            if "PRODUTO" in a and "ESTADO" in a and ("MES" in a or "MES/ANO" in a) and "PRECO MEDIO REVENDA" in a:
                header=a;break
        if header is None:diagnostics.append({"sheet":ws.title,"status":"header_not_matched"});continue
        ix={k:header.index(k) for k in ("PRODUTO","ESTADO","PRECO MEDIO REVENDA")}
        ix["month"]=header.index("MES" if "MES" in header else "MES/ANO")
        n=0
        for r in rows:
            p=norm(r[ix["PRODUTO"]]);p={"GASOLINA COMUM":"gasoline","GASOLINA":"gasoline","GASOLINA C":"gasoline","ETANOL HIDRATADO":"hydrated","ETANOL":"hydrated"}.get(p)
            if not p:continue
            day=r[ix["month"]]
            if isinstance(day,(date,datetime)):m=day.strftime("%Y-%m")
            elif re.fullmatch(r"\d{2}/\d{4}",str(day)):m=str(day)[3:]+"-"+str(day)[:2]
            elif re.match(r"^\d{4}-\d{2}",str(day)):m=str(day)[:7]
            else:continue
            if m not in MONTHS:continue
            u=UF.get(norm(r[ix["ESTADO"]]))
            try:v=num(r[ix["PRECO MEDIO REVENDA"]])
            except (ValueError,TypeError):continue
            if not u or v<=0:continue
            k=(m,u,p)
            if k in by and by[k]!=v:raise ValueError("conflicting price")
            by[k]=v;n+=1
        diagnostics.append({"sheet":ws.title,"status":"matched","selected_rows":n})
    wb.close()
    return {"receipt":receipt,"diagnostics":diagnostics,"months":{m:{u:{p:by[m,u,p] for p in ("gasoline","hydrated")} for u in UF_ABBR if all((m,u,p) in by for p in ("gasoline","hydrated"))} for m in MONTHS}}

def safe(fn,*args):
    try:return {"status":"executed",**fn(*args)}
    except Exception as e:return {"status":"unavailable","reason":f"{type(e).__name__}: {str(e)[:400]}"}
def pair_lab(months):
    out=[]
    for y in (2024,2025,2026):
        for g in GRADES.values():
            a=f"{y}-07";b=f"{y}-09"
            if a not in months or b not in months:continue
            x=months[a][g];z=months[b][g]
            if not x["n"] or not z["n"]:continue
            # same-state support; require >=10 assay observations per state at both endpoints.
            us=[u for u in sorted(set(x["states"])&set(z["states"])) if min(x["states"][u]["n"],z["states"][u]["n"])>=10]
            out.append({"year":y,"grade":g,"jul_n":x["n"],"sep_n":z["n"],"raw_change_pp":z["mean"]-x["mean"],
                "matched_states":us,"equal_state_change_pp":mean(z["states"][u]["mean"]-x["states"][u]["mean"] for u in us) if us else None})
    return out
def volume_comparison(sales,production,prices):
    if sales["status"]!="executed":return None
    sm=sales["months"];result={}
    for m,v in sm.items():
        g=v["gasoline"];e=v["hydrated"];t=target(m,"common")/100
        row={**v,"hydrated_share":e/(g+e),"common_grade_target_pct":t*100,
             "all_common_A_m3":g*(1-t),"all_common_anhydrous_m3":g*t,"all_premium_A_m3":g*.75,
             "policy_difference_vs_E27_m3":g*(t-.27),"policy_difference_vs_E30_m3":g*(t-.30)}
        if production["status"]=="executed":row.update(production["months"][m])
        assert math.isclose(row["all_common_A_m3"]+row["all_common_anhydrous_m3"],g)
        result[m]=row
    # same calendar month YoY, all eligible matched state prices; no causal claim.
    contrasts=[]
    if prices["status"]=="executed":
        for m in MONTHS:
            a=f"{int(m[:4])-1:04d}"+m[4:]
            if a not in sm:continue
            xp=prices["months"][a];zp=prices["months"][m];xs=sales["state_month"][a];zs=sales["state_month"][m]
            states=[]
            for u in sorted(set(xp)&set(zp)):
                ratio=lambda p:p["hydrated"]/p["gasoline"]
                share=lambda v:v["hydrated"]/(v["hydrated"]+v["gasoline"])
                states.append([u,100*(ratio(zp[u])-ratio(xp[u])),100*(share(zs[u])-share(xs[u]))])
            if len(states)>=2:
                xx=[s[1] for s in states];yy=[s[2] for s in states]
                contrasts.append({"month":m,"n":len(states),"r":correlation(xx,yy) if len(set(xx))>1 and len(set(yy))>1 else None,
                    "opposite_sign":sum(a*b<0 for a,b in zip(xx,yy)),"same_sign":sum(a*b>0 for a,b in zip(xx,yy))})
    return {"monthly":result,"price_share_yoy":contrasts}
def selftest():
    assert norm("Teor de Etanol")=="TEOR DE ETANOL"
    assert target("2025-07","common")==27 and target("2025-08","common")==30 and target("2026-08","common")==32 and target("2026-09","premium")==25
    s=summarize([(30,"SIM"),(27,"NAO"),(32,"SIM")],"2025-09","common")
    assert s["n"]==3 and s["near_target_1pp"]==1 and s["below_target_minus_1pp"]==1 and s["above_target_plus_1pp"]==1
    print("Synthetic summary and target checks passed")
if __name__=="__main__":
    if "--self-test" in sys.argv:selftest();sys.exit(0)
    with ThreadPoolExecutor(max_workers=4) as ex:
        labs={k:ex.submit(safe,read_lab,k,u) for k,u in ARCHIVES.items()}
        sales=ex.submit(safe,read_volumes,SALES)
        prod=ex.submit(safe,read_volumes,PRODUCTION,True)
        prices=ex.submit(safe,read_prices)
        labs={k:v.result() for k,v in labs.items()};sales=sales.result();prod=prod.result();prices=prices.result()
    months={m:s for a in labs.values() if a["status"]=="executed" for m,s in a["months"].items()}
    vc=volume_comparison(sales,prod,prices)
    # Retain only national aggregates, state-support summaries and hashes.
    sales.pop("state_month",None);prod.pop("state_month",None)
    prices["matched_state_counts"]={m:len(v) for m,v in prices.get("months",{}).items()};prices.pop("months",None)
    out={"lab":labs,"matched_state_comparisons":pair_lab(months),"sales":sales,"production":prod,"prices":prices,"volume_comparison":vc}
    print("FUEL_OBS_RESULT "+json.dumps(out,sort_keys=True,separators=(",",":"),allow_nan=False))
