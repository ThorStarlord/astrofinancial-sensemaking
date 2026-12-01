"""Matched, descriptive survey probability-to-reported-purchase analysis."""
from probe import acquire, ATTRIBUTION
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
import hashlib, io, json, math, re
import openpyxl
EXPECTED_SHA="28a7db5ab148914c03e5a54883f583ce628ed1ee178f188f29c2c70a0f615ad2"
CATEGORIES=("appliances","electronics","furniture","home_repairs","vehicles","vacations")
BINS=("zero","gt0_le25","gt25_le50","gt50_le75","gt75_le100")
def month(v):
    if isinstance(v,(date,datetime)): y,m=v.year,v.month
    else:
        if isinstance(v,float) and v.is_integer(): v=int(v)
        s=str(v).strip()
        a=re.fullmatch(r"(\d{4})[-/mM ]?(\d{1,2})(?:[-/]\d{1,2})?",s)
        if a: y,m=map(int,a.groups())
        else:
            parsed=None
            for fmt in ("%b %Y","%B %Y","%m/%Y","%m/%d/%Y","%Y-%m-%d %H:%M:%S","%b-%Y","%b-%y"):
                try: parsed=datetime.strptime(s,fmt);break
                except ValueError: pass
            if parsed is None: raise ValueError("Unqualified date encoding type "+type(v).__name__)
            y,m=parsed.year,parsed.month
    if not 2014<=y<=2026 or m not in (4,8,12): raise ValueError("Unexpected survey reference month")
    return 12*y+m-1
def tag(m): return f"{m//12:04d}-{m%12+1:02d}"
def prob(v):
    if v is None: return None
    if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=100: raise ValueError("Unqualified probability")
    return v/100
def binary(v):
    if v is None: return None
    if type(v) not in (int,float) or v not in (0,1): raise ValueError("Unqualified purchase checkbox")
    return int(v)
def coded(v,allowed):
    if v is None: return None
    if v not in allowed: raise ValueError("Unqualified budget/income code")
    return int(v)
def bin_of(p):
    return BINS[0] if p==0 else BINS[1] if p<=.25 else BINS[2] if p<=.5 else BINS[3] if p<=.75 else BINS[4]
def summary(values):
    n=len(values)
    if n<30: return {"n":n,"suppressed":True}
    q=sum(p for p,y,_ in values)/n
    ybar=sum(y for p,y,_ in values)/n
    return {"n":n,"mean_probability":q,"reported_purchase_rate":ybar,"prediction_minus_observation":q-ybar,
            "brier":sum((p-y)**2 for p,y,_ in values)/n,"in_sample_category_constant_brier":ybar*(1-ybar)}
def main():
    raw,receipt=acquire()
    if receipt["sha256"]!=EXPECTED_SHA: raise ValueError("Workbook bytes changed since schema inspection")
    wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    if wb.sheetnames!=["Data"]: raise ValueError("Unexpected worksheets")
    ws=wb["Data"]
    source_notice=next(ws.values)[0]
    if not isinstance(source_notice,str) or "Federal Reserve Bank of New York" not in source_notice: raise ValueError("Missing original attribution")
    receipt["workbook_notice"]=source_notice
    names=next(ws.iter_rows(min_row=2,max_row=2,values_only=True))
    expected=["userid","date","k2e","qsp15new"]+[f"qsp3_{i}" for i in range(1,10)]+[f"qsp4_{i}" for i in range(1,7)]
    if len(set(names))!=len(names) or not set(expected)<=set(names): raise ValueError("Schema mismatch")
    cols={k:names.index(k) for k in expected}
    rows={}; wave_counts=Counter(); all_rows=0; missing_keys=0; invalid_checkboxes=Counter()
    first=2017*12+3; last=2024*12+11
    for v in ws.iter_rows(min_row=3,values_only=True):
        all_rows+=1
        u,d=v[cols["userid"]],v[cols["date"]]
        if u is None or d is None: missing_keys+=1; continue
        m=month(d)
        if m<first or m>last: continue
        if not isinstance(u,(str,int,float)) or isinstance(u,bool): raise ValueError("Unqualified panel identifier")
        key=(u,m)
        if key in rows: raise ValueError("Duplicate panel key")
        past=[binary(v[cols[f"qsp3_{i}"]]) for i in range(1,10)]
        # Do not interpret an unanswered block, all-zero block, or contradictory none as a purchase absence.
        if any(x is None for x in past): y=None;invalid_checkboxes["incomplete"]+=1
        elif not any(past): y=None;invalid_checkboxes["all_zero"]+=1
        elif past[7]==1 and sum(past)!=1: y=None;invalid_checkboxes["contradictory_none"]+=1
        else: y=past[:6]
        p=[prob(v[cols[f"qsp4_{i}"]]) for i in range(1,7)]
        budget=coded(v[cols["k2e"]],{1,2}); income=coded(v[cols["qsp15new"]],{1,2,3})
        rows[key]=(p,y,budget,income)
        wave_counts[tag(m)]+=1
    if all_rows!=33782 or missing_keys: raise ValueError("Source row coverage or key missingness mismatch")
    if len(wave_counts)!=24: raise ValueError("Expected 24 survey waves")
    per=defaultdict(list); bybin=defaultdict(list); strata=defaultdict(list); bywave=defaultdict(list)
    origin_count=0; matched=0; ids=set(); pair_counts=Counter(); missing=Counter()
    for (u,m),(p,prev_y,budget,income) in rows.items():
        if m+4>last: continue
        origin_count+=1
        nxt=rows.get((u,m+4))
        if nxt is None: continue
        matched+=1; ids.add(u); pair_counts[tag(m)]+=1
        y=nxt[1]
        for i,k in enumerate(CATEGORIES):
            if p[i] is None: missing[k+":missing_probability"]+=1
            if y is None: missing[k+":missing_followup_block"]+=1
            if p[i] is None or y is None: continue
            v=(p[i],y[i],None if prev_y is None else prev_y[i])
            per[k].append(v);bybin[(k,bin_of(p[i]))].append(v);bywave[(k,tag(m))].append(v)
            strata[(k,"budget",str(budget) if budget is not None else "missing")].append(v)
            strata[(k,"income_variability",str(income) if income is not None else "missing")].append(v)
    if matched==0 or len(per)!=6: raise ValueError("No valid matched observations")
    result={"source":receipt,"protocol_sha256":hashlib.sha256(Path(__file__).with_name("ANALYSIS-PROTOCOL.md").read_bytes()).hexdigest(),"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "coverage":{"source_rows":all_rows,"selected_wave_rows":len(rows),"origin_wave_rows":origin_count,"matched_pairs":matched,"unique_matched_panel_ids_count":len(ids),"wave_counts":dict(sorted(wave_counts.items())),"pair_counts_by_origin_wave":dict(sorted(pair_counts.items())),"invalid_checkbox_blocks":dict(invalid_checkboxes),"missing_by_category":dict(missing)},
            "category":{k:summary(per[k]) for k in CATEGORIES},
            "calibration":{k:{b:summary(bybin[k,b]) for b in BINS} for k in CATEGORIES},
            "strata":{k:{axis:{v:summary(strata[k,axis,v]) for v in levels} for axis,levels in (("budget",("1","2","missing")),("income_variability",("1","2","3","missing")))} for k in CATEGORIES},
            "by_origin_wave":{k:{tag(m):summary(bywave[k,tag(m)]) for m in range(first,last,4)} for k in CATEGORIES},
            "method":"unweighted observed panel pairs; probability in next 4 months vs self-reported purchase in past 4 months at next wave; month-level timing; descriptive repeated observations; no causal or population claim; n<30 summaries suppressed"}
    print("ACTION_RESULT "+json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__": main()
