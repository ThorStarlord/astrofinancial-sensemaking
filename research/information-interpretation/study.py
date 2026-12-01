"""Descriptive reference-date comparison; no individual or causal inference."""
from pathlib import Path
import bisect
from collections import Counter
from datetime import date
import hashlib
import json
import math
import statistics as st
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
def digest(raw): return hashlib.sha256(raw).hexdigest()
def read(p): return json.loads(p.read_text())
def get(url, accept="application/json"):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"Accept": accept, "User-Agent": "AstrofinancialSensemakingResearch/0.5"}), timeout=45) as response:
                raw = response.read(3_000_001)
                status = response.status
            if status != 200 or len(raw) > 3_000_000:
                raise ValueError("Invalid source response")
            return raw, {"url": url, "status": status, "sha256": digest(raw), "bytes": len(raw)}
        except HTTPError as e:
            if e.code not in (502, 503, 504) or attempt == 2: raise
            time.sleep(2 * (attempt + 1))

def acquire():
    old = read(ROOT / "human-mediated/aggregate-result.json")
    raw, schema = get(old["schema"]["url"], "application/xml")
    root = ET.fromstring(raw)
    local = lambda x: x.tag.rsplit("}", 1)[-1]
    matches = [e for e in root.iter() if local(e) == "EntitySet" and e.get("Name") == "ExpectativasMercadoInflacao12Meses"]
    if len(matches) != 1: raise ValueError("Missing entity set")
    types = [e for e in root.iter() if local(e) == "EntityType" and e.get("Name") == matches[0].get("EntityType").rsplit(".", 1)[-1]]
    if len(types) != 1: raise ValueError("Missing entity type")
    fields = {e.get("Name"): e.get("Type") for e in types[0] if local(e) == "Property"}
    if any(fields.get(k) != v for k, v in old["schema"]["fields"].items()): raise ValueError("Schema mismatch")
    schema["fields"] = old["schema"]["fields"]
    data = {0: {}, 1: {}}
    receipts = []
    if len(old["survey_receipts"]) != 7: raise ValueError("Expected seven frozen source receipts")
    for year, prior in zip(range(2019, 2026), old["survey_receipts"]):
        for base in (0, 1):
            url = prior["url"]
            if url.count("baseCalculo%20eq%200%29") != 1: raise ValueError("Unexpected query")
            if base: url = url.replace("baseCalculo%20eq%200%29", "baseCalculo%20eq%201%29")
            raw, rec = get(url)
            if not base and rec["sha256"] != prior["sha256"]: raise ValueError("Prior source bytes changed")
            obj = json.loads(raw)
            rows = obj["value"]
            if not isinstance(rows, list) or len(rows) > 366 or any(k.endswith("nextLink") for k in obj): raise ValueError("Unexpected coverage or pagination")
            prev = None
            for row in rows:
                d = date.fromisoformat(row["Data"])
                m = float(row["Mediana"]); s = float(row["DesvioPadrao"]); n = row["numeroRespondentes"]
                if row["Indicador"] != "IPCA" or row["Suavizada"] != "S" or row["baseCalculo"] != base or d.year != year or d.weekday() > 4 or d in data[base] or (prev and d <= prev):
                    raise ValueError("Unexpected date or selection")
                if not math.isfinite(m) or not math.isfinite(s) or s < 0 or type(n) is not int or n < 2: raise ValueError("Invalid aggregate fields")
                data[base][d] = (m, s, n)
                prev = d
            rec.update(year=year, base=base, rows=len(rows))
            receipts.append(rec)
            print("SOURCE " + json.dumps(rec, sort_keys=True), flush=True)
    if len(data[0]) != 1760: raise ValueError("Base 0 coverage changed")
    return data, receipts, schema

def sign(x): return "up" if x > 1e-8 else "down" if x < -1e-8 else "tie"
def delta(data, a, b):
    if a not in data or b not in data: return None
    return [round(y-x, 10) for x, y in zip(data[a], data[b])]
def stats(values):
    if not values: return {"n": 0}
    return {"n": len(values), "mean_signed": st.mean(values), "mean_absolute": st.mean(map(abs, values)),
            "median_absolute": st.median(map(abs, values)), "directions": dict(Counter(sign(x) for x in values))}
def summarize(rows):
    out = {}
    for cat in ("all", "hold", "hike", "cut"):
        subset = [x for x in rows if cat == "all" or x["direction"] == cat]
        result = {"meetings": len(subset)}
        for h in ("a1", "a5"):
            per = {}
            for base in ("0", "1"):
                # Use identical events for event and pre-interval summaries.
                matched = [x["windows"][h]["bases"][base] for x in subset if h in x["windows"] and all(x["windows"][h]["bases"][base][k] is not None for k in ("event", "pre"))]
                per[base] = {period: {name: stats([x[period][i] for x in matched]) for i, name in enumerate(("median_pp", "sd_pp", "respondents"))} for period in ("pre", "event")}
            pair = [x["windows"][h]["bases"] for x in subset if h in x["windows"] and all(x["windows"][h]["bases"][b][p] is not None for b in ("0","1") for p in ("event","pre"))]
            per["paired"] = {"n":len(pair), "median_sign_agreement":sum(sign(x["0"]["event"][0]) == sign(x["1"]["event"][0]) for x in pair),
                            "sd_sign_agreement":sum(sign(x["0"]["event"][1]) == sign(x["1"]["event"][1]) for x in pair),
                            "base1_larger_abs_median":sum(abs(x["1"]["event"][0]) > abs(x["0"]["event"][0])+1e-8 for x in pair),
                            "base1_larger_abs_sd":sum(abs(x["1"]["event"][1]) > abs(x["0"]["event"][1])+1e-8 for x in pair)}
            result[h] = per
        out[cat] = result
    return out

def main():
    data, receipts, schema = acquire()
    ledger_path = ROOT / "agency-institutional-mediation/meetings.json"
    ledger_raw = ledger_path.read_bytes()
    prior = read(ROOT / "agency-institutional-mediation/aggregate-result.json")
    if digest(ledger_raw) != prior["ledger_sha256"]: raise ValueError("Prior ledger hash mismatch")
    ledger = json.loads(ledger_raw)
    meetings = ledger["meetings"]
    if [x["number"] for x in meetings] != list(range(220, 276)): raise ValueError("Meeting sequence mismatch")
    dates = sorted(data[0]); rows = []; last = ledger["prior_target_pct"]
    for m in meetings:
        d = date.fromisoformat(m["decision_date"]); j = bisect.bisect_left(dates, d)
        rate = m["target_pct"]
        row = {"number": m["number"], "decision_date": str(d), "direction": "hike" if rate > last else "cut" if rate < last else "hold", "windows": {}, "excluded": {}}
        last = rate
        for name, steps in (("a1", 1), ("a5", 5)):
            if j >= len(dates) or dates[j] != d or j-steps-2 < 0 or j+steps >= len(dates):
                row["excluded"][name] = "reference calendar boundary or absent decision date"; continue
            before, p1, after = dates[j-steps-2], dates[j-1], dates[j+steps]
            if max((p1-before).days, (after-p1).days) > 15:
                row["excluded"][name] = "calendar span >15 days"; continue
            row["windows"][name] = {"dates": [str(before), str(p1), str(after)], "reference_transitions": steps+1,
                "bases": {str(b): {"pre":delta(data[b], before, p1), "event":delta(data[b], p1, after)} for b in (0,1)}}
        rows.append(row)
    shared = sorted(data[0].keys() & data[1].keys())
    result = {"evidence_status": "descriptive rolling aggregate forecast statistics, not individual response or causal effect",
              "source": "BCB Focus smoothed forward 12-month IPCA, ODbL, base codes 0 and 1",
              "protocol_sha256": digest((HERE/"PROTOCOL.md").read_bytes()), "runner_sha256": digest(Path(__file__).read_bytes()),
              "ledger_sha256": digest(ledger_raw), "schema": schema, "receipts": receipts,
              "coverage": {"base0": len(data[0]), "base1":len(data[1]), "shared":len(shared), "base0_only":len(data[0])-len(shared), "base1_only":len(data[1])-len(shared),
                           "base1_count_greater":sum(data[1][d][2] > data[0][d][2] for d in shared)},
              "daily_base1_minus_base0": {name: stats([data[1][d][i]-data[0][d][i] for d in shared]) for i,name in enumerate(("median_pp","sd_pp","respondents"))},
              "summary": summarize(rows), "rows": rows}
    (HERE/"aggregate-result.json").write_text(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print("INTERPRETATION_SUMMARY " + json.dumps({k:result[k] for k in ("coverage","daily_base1_minus_base0","summary")}, sort_keys=True), flush=True)
if __name__ == "__main__": main()
