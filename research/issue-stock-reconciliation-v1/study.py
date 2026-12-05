"""Research-only exact-issue stock/cash reconciliation. No raw source publication."""
import csv
import hashlib
import io
import json
import re
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = "https://www.tesourotransparente.gov.br/ckan/"
PKGS = {
    "stock": ("estoque-do-tesouro-direto", "4d4dac3b-96d2-4011-92c9-ddf7d8392622", "650cdc18-0513-4bb1-9222-003ad1c11ac7"),
    "sales": ("vendas-do-tesouro-direto", "f0468ecc-ae97-4287-89c2-6d8139fb4343", "e5f90e3a-8f8d-4895-9c56-4bb2f7877920"),
    "early": ("resgates-do-tesouro-direto", "f30db6e4-6123-416c-b094-be8dfc823601", "30c2b3f5-6edd-499a-8514-062bfda0f61a"),
    "maturity": ("resgates-do-tesouro-direto", "f30db6e4-6123-416c-b094-be8dfc823601", "9180ec46-5d73-49ab-bd26-f16e2b323f74"),
    "coupon": ("resgates-do-tesouro-direto", "f30db6e4-6123-416c-b094-be8dfc823601", "de2af5cf-9dbd-4566-b933-da6871cce030"),
}
KINDS = ("sales", "early", "maturity", "coupon")
MONTHS = ("2026-06", "2026-07", "2026-08", "2026-09")
PAYOUT = {"tesouro educa+", "tesouro renda+", "tesouro renda+ aposentadoria extra"}
ZERO = D(0)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def get(url, cap):
    require(url.startswith(BASE), "unexpected source host")
    with urlopen(Request(url, headers={"User-Agent": "AstrofinancialSensemakingResearch/1.0"}), timeout=60) as r:
        raw = r.read(cap + 1)
        require(r.status == 200 and len(raw) <= cap, "source status or size")
    return raw, hashlib.sha256(raw).hexdigest()


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().strip().lower()


def num(s):
    a = s.strip()
    if "," in a:
        a = a.replace(".", "").replace(",", ".")
    require(bool(re.fullmatch(r"-?\d+(?:\.\d+)?", a)), "unrecognized numeric format")
    return D(a)


def month(s):
    for fmt in ("%m/%Y", "%m/%y", "%d/%m/%Y", "%Y-%m", "%Y-%m-%d"):
        try:
            return datetime.strptime(s.strip(), fmt).strftime("%Y-%m")
        except ValueError:
            pass
    raise ValueError("unrecognized reference date")


def load(kind):
    name, pid, rid = PKGS[kind]
    meta, mh = get(BASE + "api/3/action/package_show?id=" + name, 2_000_000)
    obj = json.loads(meta)
    p = obj["result"]
    require(obj["success"] and p["id"] == pid and p["license_id"] == "odc-odbl" and p["isopen"], "license/identity")
    rs = [r for r in p["resources"] if r["id"] == rid and r["format"].upper() == "CSV" and r["state"] == "active"]
    require(len(rs) == 1, "resource identity")
    raw, digest = get(rs[0]["url"], 20_000_000)
    try:
        txt = raw.decode("utf-8-sig")
        enc = "utf-8-sig"
    except UnicodeDecodeError:
        txt = raw.decode("latin1")
        enc = "latin1"
    reader = csv.DictReader(io.StringIO(txt), delimiter=";")
    fields = {norm(x): x for x in reader.fieldnames}
    date_field = "mes estoque" if kind == "stock" else "data de liquidacao da venda" if kind == "sales" else "data resgate"
    v_field = "valor estoque" if kind == "stock" else "valor"
    required = {"tipo titulo", "vencimento do titulo", date_field, "quantidade", v_field}
    if kind != "early":
        required.add("pu")
    require(required == set(fields), f"{kind}: unexpected headers {list(fields)}")
    rows, dates, flags = {}, Counter(), Counter()
    precision = Counter()
    for a in reader:
        m = month(a[fields[date_field]])
        dates[m] += 1
        if m not in (MONTHS if kind == "stock" else MONTHS[1:]):
            continue
        label = norm(a[fields["tipo titulo"]])
        mat = datetime.strptime(a[fields["vencimento do titulo"]].strip(), "%d/%m/%Y").date().isoformat()
        key = (m, label, mat)
        v = num(a[fields[v_field]])
        q = num(a[fields["quantidade"]]) if a[fields["quantidade"]].strip() else None
        if v < 0 or (q is not None and q < 0):
            flags["negative cash/quantity"] += 1
        if q is not None:
            precision[str(-q.as_tuple().exponent)] += 1
        if kind == "stock":
            pu = num(a[fields["pu"]])
            require(key not in rows, "duplicate stock key")
            require(q is not None and q > 0 and pu > 0 and v > 0, "invalid stock")
            rows[key] = (v, q, pu)
        else:
            old = rows.setdefault(key, [ZERO, ZERO, 0, 0])
            old[0] += v
            if q is not None:
                old[1] += q
                old[2] += 1
            old[3] += 1
    require(rows and not flags, f"{kind}: invalid/empty selected data")
    return rows, {"url": rs[0]["url"], "sha256": digest, "metadata_sha256": mh,
                  "bytes": len(raw), "modified": rs[0].get("last_modified"), "license": p["license_id"],
                  "encoding": enc, "headers": reader.fieldnames, "source_rows": sum(dates.values()),
                  "min_month": min(dates), "max_month": max(dates),
                  "selected_keys": len(rows), "quantity_decimal_digits": dict(precision),
                  "selected_rows": len(rows) if kind == "stock" else sum(x[3] for x in rows.values()),
                  "flags": dict(flags)}


def decompose(a, b):
    v0, q0, p0 = a
    v1, q1, p1 = b
    quantity = (p0 + p1) * (q1 - q0) / 2
    unit_value = (q0 + q1) * (p1 - p0) / 2
    reporting = (v1 - p1*q1) - (v0 - p0*q0)
    require(v1 - v0 == quantity + unit_value + reporting, "decomposition identity")
    return quantity, unit_value, reporting


def compare(stock, cash, opening, closing):
    a = {k[1:]: v for k, v in stock.items() if k[0] == opening}
    b = {k[1:]: v for k, v in stock.items() if k[0] == closing}
    flows = {kind: {k[1:]: v for k, v in cash[kind].items() if k[0] == closing} for kind in KINDS}
    keys = set(a) | set(b) | set().union(*(set(v) for v in flows.values()))
    categories = Counter()
    money = defaultdict(lambda: defaultdict(D))
    counts = defaultdict(Counter)
    residual_examples = []
    boundaries = []
    bins = Counter()
    payout_maturity = []
    for key in sorted(keys):
        label, maturity = key
        row = {k: flows[k].get(key) for k in KINDS}
        c = {k: row[k][0] if row[k] else ZERO for k in KINDS}
        net = c["sales"] - c["early"] - c["maturity"] - c["coupon"]
        status = "continuing" if key in a and key in b else "opening_only" if key in a else "closing_only" if key in b else "flow_only"
        categories[status] += 1
        counts[label][status] += 1
        for group in ("all", label):
            z = money[group]
            for k, v in c.items():
                z[k] += v
            z["net_cash"] += net
            z["opening_stock"] += a[key][0] if key in a else ZERO
            z["closing_stock"] += b[key][0] if key in b else ZERO
        if status != "continuing":
            delta = (b[key][0] if key in b else ZERO) - (a[key][0] if key in a else ZERO)
            for group in ("all", label):
                money[group]["boundary_change"] += delta
                money[group]["boundary_net_cash"] += net
            boundaries.append({"key": key, "status": status, "reported_sum_change_brl": delta, "cash_brl": c,
                               "opening_q": a[key][1] if key in a else None,
                               "closing_q": b[key][1] if key in b else None,
                               "reported_flow_q": {k: row[k][1] if row[k] is not None and row[k][2] == row[k][3] else None for k in KINDS[:3]}})
            continue
        v0, q0, p0 = a[key]
        v1, q1, p1 = b[key]
        qe, pe, re = decompose(a[key], b[key])
        for group in ("all", label):
            z = money[group]
            z["continuing_change"] += v1-v0
            z["quantity_effect"] += qe
            z["accrual_pu_effect"] += pe
            z["reporting_effect"] += re
            z["continuing_net_cash"] += net
        missing_qty = any(row[k] is not None and row[k][2] != row[k][3] for k in KINDS[:3])
        if label in PAYOUT and row["maturity"] is not None:
            counts[label]["payout_maturity_unresolved"] += 1
            bins["payout_maturity_unresolved"] += 1
            pq = {k: row[k][1] if row[k] else ZERO for k in KINDS[:3]}
            payout_maturity.append({"key": key, "cash_brl": c["maturity"], "reported_maturity_quantity": row["maturity"][1],
                                    "q_open": q0, "q_close": q1, "reported_flow_q": pq,
                                    "unreported_categories": [k for k in KINDS[:3] if row[k] is None],
                                    "complete_reported_quantities": not missing_qty,
                                    "residual_without_maturity_retirement": (q1-q0)-(pq["sales"]-pq["early"]) if not missing_qty else None,
                                    "residual_with_maturity_retirement": (q1-q0)-(pq["sales"]-pq["early"]-pq["maturity"]) if not missing_qty else None,
                                    "reported_pu_open": p0, "reported_pu_close": p1})
            continue
        if missing_qty:
            bins["missing_quantity"] += 1
            counts[label]["missing_quantity"] += 1
            continue
        q = {k: row[k][1] if row[k] else ZERO for k in KINDS[:3]}
        residual = (q1-q0) - (q["sales"]-q["early"]-q["maturity"])
        amount = abs(residual)*p0
        label_bin = "le_0.1" if abs(residual) <= D(".1") else "le_1" if abs(residual) <= 1 else "le_10" if abs(residual) <= 10 else "gt_10"
        bins[label_bin] += 1
        counts[label][label_bin] += 1
        if any(row[k] is None for k in KINDS[:3]):
            bins["at_least_one_unreported_category"] += 1
        for group in ("all", label):
            money[group]["absolute_quantity_residual_at_opening_pu"] += amount
            money[group]["signed_quantity_residual_at_opening_pu"] += residual*p0
        residual_examples.append({"key": key, "q_open": q0, "q_close": q1, "reported_flow_q": q,
                                  "unreported_categories": [k for k in KINDS[:3] if row[k] is None],
                                  "quantity_residual": residual, "abs_residual_brl_at_opening_pu": amount})
    for group, z in money.items():
        z["stock_change"] = z["closing_stock"]-z["opening_stock"]
        z["cash_stock_residual"] = z["stock_change"]-z["net_cash"]
        require(z["stock_change"] == z["continuing_change"]+z["boundary_change"], "boundary identity")
        require(z["continuing_change"] == z["quantity_effect"]+z["accrual_pu_effect"]+z["reporting_effect"], "continuing identity")
        require(z["net_cash"] == z["continuing_net_cash"]+z["boundary_net_cash"], "cash identity")
    return {"opening": opening, "closing": closing, "key_counts": dict(categories), "quantity_diagnostic": dict(bins),
            "totals_brl": dict(money["all"]), "by_label": {k: {"counts": dict(counts[k]), "money_brl": dict(v)} for k,v in money.items() if k != "all"},
            "largest_quantity_residual_examples": sorted(residual_examples, key=lambda r: r["abs_residual_brl_at_opening_pu"], reverse=True)[:3],
            "boundaries": boundaries, "payout_maturity_unresolved": payout_maturity}


def main():
    with ThreadPoolExecutor(max_workers=2) as ex:
        loaded = dict(zip(PKGS, ex.map(load, PKGS)))
    stock, receipt = loaded["stock"]
    flows = {k: loaded[k][0] for k in KINDS}
    prior_stock = json.loads((ROOT/"stock-exposure-v1/stock-source-receipt.json").read_text(encoding="utf-8"))
    prior_cash = json.loads((ROOT/"portfolio-allocation/source-receipt.json").read_text(encoding="utf-8"))["source"]["receipts"]
    receipts = {k: v[1] for k,v in loaded.items()}
    for k, v in receipts.items():
        previous = prior_stock["source"]["sha256"] if k == "stock" else prior_cash[k]["csv"]["sha256"]
        v["previous_sha256"] = previous
        v["matches_previous"] = v["sha256"] == previous
    months = [compare(stock, flows, a, b) for a,b in zip(MONTHS, MONTHS[1:])]
    prev_cash_rows = {x["period"]: x for x in json.loads((ROOT/"portfolio-allocation/monthly.json").read_text(encoding="utf-8"))}
    checks = []
    for row in months:
        m = row["closing"]
        for kind in KINDS:
            diff = row["totals_brl"][kind] - D(str(prev_cash_rows[m]["total"][kind]))
            checks.append({"month": m, "kind": kind, "difference_brl": diff, "within_cent": abs(diff) <= D(".01")})
    for m in MONTHS:
        total = sum(v[0] for k,v in stock.items() if k[0] == m)
        diff = total - D(str(prior_stock["result"]["stock_bn"][m]))*D(10**9)
        checks.append({"month": m, "kind": "stock", "difference_brl": diff, "within_cent": abs(diff) <= D(".01")})
    print("RESULT " + json.dumps({"receipts": receipts, "checks": checks, "months": months}, default=str, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
