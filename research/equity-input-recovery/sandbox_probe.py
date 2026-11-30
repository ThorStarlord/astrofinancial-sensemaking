"""One sandbox compatibility request; no raw observations in output."""
import hashlib, json, math, urllib.request, urllib.error
from collections import Counter
from datetime import datetime, date
from pathlib import Path
import csv, io, runpy

URL="https://developers.lummios.com.br/v1/tickers/PETR4/historico-ajustado?data_inicio=2024-01-02&data_fim=2025-12-30"
EX=["2024-04-26","2024-05-03","2024-06-12","2024-08-22","2024-12-12","2024-12-26","2025-04-17","2025-06-03","2025-08-22","2025-12-23"]
frozen=runpy.run_path("research/fixed-axis-reentry/reproduce_ephemeris.py")["reproduce"]()
dates=[datetime.fromisoformat(r["timestamp"]).date().isoformat() for r in csv.DictReader(io.StringIO(frozen.decode()))]
assert len(dates)==501
out={"source":"Lummios documented anonymous integration sandbox; PETR4 only","url":URL,"expected_dates":len(dates),"purpose":"provider compatibility only, no financial result"}
try:
    req=urllib.request.Request(URL,headers={"Accept":"application/json","User-Agent":"AstrofinancialSensemakingIntegrationProbe/0.4.3"})
    with urllib.request.urlopen(req,timeout=45) as response:
        raw=response.read(2_000_001)
        out["http_status"]=response.status
except urllib.error.HTTPError as e:
    out["http_status"]=e.code
    out["status"]="not_evaluable_http"
    print("EQUITY_PROBE "+json.dumps(out)); raise SystemExit(0)
except (urllib.error.URLError,TimeoutError) as e:
    out["status"]="not_evaluable_network"
    out["error_type"]=type(e).__name__
    print("EQUITY_PROBE "+json.dumps(out)); raise SystemExit(0)
if len(raw)>2_000_000: raise ValueError("unexpected payload size")
out["response_sha256"]=hashlib.sha256(raw).hexdigest()
rows=json.loads(raw)
if not isinstance(rows,list) or not all(isinstance(x,dict) for x in rows):
    out["status"]="unexpected_response_shape"; print("EQUITY_PROBE "+json.dumps(out)); raise SystemExit(0)
out["rows"]=len(rows)
required={"date","close_raw","adj_factor_price","adj_factor_total_return","adj_close_price","adj_close_tr"}
out["missing_required_fields_rows"]=sum(not required.issubset(r) for r in rows)
if not rows or out["missing_required_fields_rows"]:
    out["status"]="incomplete_schema"; print("EQUITY_PROBE "+json.dumps(out)); raise SystemExit(0)
by={}
duplicates=0; invalid=0; arithmetic=Counter(); status=Counter(); flag_count=0
for r in rows:
    d=date.fromisoformat(r["date"]).isoformat()
    if d in by: duplicates+=1
    by[d]=r
    status[str(r.get("quality_status"))]+=1
    flag_count+=int(r.get("event_flags_json") not in (None,"",{},[]))
    try:
        p,s,t,sp,tp=[float(r[k]) for k in ["close_raw","adj_factor_price","adj_factor_total_return","adj_close_price","adj_close_tr"]]
        if not all(math.isfinite(v) and v>0 for v in (p,s,t,sp,tp)): raise ValueError
    except (ValueError,TypeError):
        invalid+=1; continue
    for k,actual,expected in [("split",sp,p*s),("total_return",tp,p*t)]:
        arithmetic[k]+=int(abs(actual-expected)>max(.001,abs(actual)*1e-5))
out.update({"duplicates":duplicates,"invalid_price_or_factor_rows":invalid,"quality_status_counts":dict(status),"rows_with_event_flags":flag_count,
            "factor_arithmetic_mismatch_counts":dict(arithmetic),"missing_expected_dates":sorted(set(dates)-set(by)),"extra_dates":sorted(set(by)-set(dates))})
if duplicates or invalid or out["missing_expected_dates"] or out["extra_dates"]:
    out["status"]="coverage_or_value_screen_failed"
else:
    movements=0; split_changes=0
    for d in EX:
        i=dates.index(d); p=by[dates[i-1]]; q=by[d]
        movements+=int(float(q["adj_factor_total_return"])>float(p["adj_factor_total_return"]))
        split_changes+=int(abs(float(q["adj_factor_price"])-float(p["adj_factor_price"]))>1e-8)
    out["known_cash_ex_sessions"]=len(EX)
    out["total_return_factor_increases_across_known_ex_sessions"]=movements
    out["split_factor_changes_across_known_cash_ex_sessions"]=split_changes
    # Outcome-blind diagnosis of the observed adjustment-boundary mismatch.
    # Report only movement direction and flags relative to known ex-session dates.
    prior_sha="c7433ea1046e927aeae2335c612c6c8abe5ec529775ced8659c009a6b8e173b7"
    out["same_response_as_first_probe"]=out["response_sha256"]==prior_sha
    factors=[float(by[d]["adj_factor_total_return"]) for d in dates]
    out["distinct_total_return_factors"]=len(set(factors))
    delta=[0]+[int(q>p)-int(q<p) for p,q in zip(factors,factors[1:])]
    out["factor_movements_all_sessions"]={"increases":delta.count(1),"decreases":delta.count(-1)}
    windows=[]
    for d in EX:
        i=dates.index(d)
        flags=[]
        for off in [-2,-1,0,1,2]:
            k=i+off
            row=by[dates[k]]
            flags.append({"session_offset_from_ex":off,"factor_change_direction":delta[k],"flag_present":row.get("event_flags_json") not in (None,"",{},[])})
        windows.append({"known_ex_date":d,"window":flags})
    out["entitlement_boundary_diagnostics"]=windows
    out["status"]="structural_screen_passed" if not any(arithmetic.values()) else "factor_arithmetic_screen_failed"
print("EQUITY_PROBE "+json.dumps(out,sort_keys=True))
