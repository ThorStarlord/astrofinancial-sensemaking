"""Research-only observed opportunity and opening-exposure comparison."""
import csv
import io
import json
import runpy
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
old = runpy.run_path(str(ROOT / "issue-stock-reconciliation-v1/study.py"))
get, norm, num, require = (old[k] for k in ("get", "norm", "num", "require"))
MONTHS = old["MONTHS"]
ZERO = D(0)
QUOTE_PACKAGE = "df56aa42-484a-4a59-8184-7676580c81e3"
QUOTE_RESOURCE = "796d2059-14e9-44e3-80c9-2d9e30b405c1"


def quotes():
    raw, mh = get(old["BASE"] + "api/3/action/package_show?id=taxas-dos-titulos-ofertados-pelo-tesouro-direto", 2_000_000)
    obj = json.loads(raw)
    p = obj["result"]
    require(obj["success"] and p["id"] == QUOTE_PACKAGE and p["license_id"] == "odc-odbl" and p["isopen"], "quote identity/license")
    rs = [r for r in p["resources"] if r["id"] == QUOTE_RESOURCE and r["format"].upper() == "CSV" and r["state"] == "active"]
    require(len(rs) == 1, "quote resource")
    b, digest = get(rs[0]["url"], 30_000_000)
    try:
        text = b.decode("utf-8-sig")
        enc = "utf-8-sig"
    except UnicodeDecodeError:
        text = b.decode("latin1")
        enc = "latin1"
    reader = csv.DictReader(io.StringIO(text), delimiter=";")
    f = {norm(x): x for x in reader.fieldnames}
    expected = {"tipo titulo", "data vencimento", "data base", "taxa compra manha", "taxa venda manha",
                "pu compra manha", "pu venda manha", "pu base manha"}
    require(set(f) == expected, "quote headers")
    rows, flags, dates, labels = {}, Counter(), defaultdict(set), Counter()
    all_dates = set()
    total = selected = 0
    for row in reader:
        total += 1
        date = datetime.strptime(row[f["data base"]].strip(), "%d/%m/%Y").date().isoformat()
        all_dates.add(date)
        m = date[:7]
        if m not in MONTHS[1:]:
            continue
        label = norm(row[f["tipo titulo"]])
        mat = datetime.strptime(row[f["data vencimento"]].strip(), "%d/%m/%Y").date().isoformat()
        key = (m, label, mat, date)
        require(key not in rows, "duplicate quote key")
        selected += 1
        dates[m].add(date)
        labels[label] += 1
        def positive(field):
            try:
                value = num(row[f[field]])
            except ValueError:
                flags[field + ": unavailable"] += 1
                return False
            if value <= 0:
                flags[field + ": nonpositive"] += 1
                return False
            return True
        rows[key] = (positive("pu compra manha"), positive("pu venda manha"))
    require(rows and all(dates[m] for m in MONTHS[1:]), "quote coverage")
    out = defaultdict(lambda: [0, 0, 0])
    for (m, label, mat, date), (buy, sell) in rows.items():
        v = out[m, label, mat]
        v[0] += 1
        v[1] += int(buy)
        v[2] += int(sell)
    return dict(out), {"url": rs[0]["url"], "sha256": digest, "metadata_sha256": mh,
                       "bytes": len(b), "modified": rs[0].get("last_modified"), "license": p["license_id"],
                       "encoding": enc, "headers": reader.fieldnames, "source_rows": total,
                       "source_date_min": min(all_dates), "source_date_max": max(all_dates),
                       "selected_rows": selected, "selected_issue_months": len(out),
                       "observed_quote_dates": {m: len(v) for m, v in dates.items()},
                       "selected_labels": dict(labels), "flags": dict(flags)}


def intensity(flow, opening_q):
    if flow is None:
        return ZERO  # no reported contribution only
    if flow[2] != flow[3]:
        return None
    return D(100) * flow[1] / opening_q


def classify(quote, sales):
    return ("positive_buy_quote" if quote and quote[1] else
            "quote_without_positive_buy_pu" if quote else "no_exact_quote") + "/" + (
            "reported_purchase" if sales and sales[0] > 0 else "no_reported_purchase")


def summarize(rows):
    n = len(rows)
    opening = sum((r["opening_stock_brl"] for r in rows if r["opening_stock_brl"] is not None), ZERO)
    prior = [r for r in rows if r["opening_stock_brl"] is not None]
    def cash(side, population):
        return sum((r[side + "_cash_brl"] for r in population), ZERO)
    def quantity(side):
        vals = [r[side + "_qty_intensity_pct"] for r in prior if r[side + "_qty_intensity_pct"] is not None]
        return {"n": len(vals), "median_pct": median(vals) if vals else None,
                "max_pct": max(vals) if vals else None}
    return {"issue_months": n, "opening_stock_keys": len(prior),
            "closing_stock_keys": sum(r["closing_stock_present"] for r in rows),
            "opening_stock_brl": opening,
            "purchase_cash_brl": cash("purchase", rows), "early_cash_brl": cash("early", rows),
            "purchase_cash_opening_keys_brl": cash("purchase", prior),
            "early_cash_opening_keys_brl": cash("early", prior),
            "purchase_cash_over_opening_stock_pct": D(100)*cash("purchase", prior)/opening if opening else None,
            "early_cash_over_opening_stock_pct": D(100)*cash("early", prior)/opening if opening else None,
            "purchase_qty_intensity": quantity("purchase"), "early_qty_intensity": quantity("early"),
            "purchase_reported_rows": sum(r["purchase_present"] for r in rows),
            "early_reported_rows": sum(r["early_present"] for r in rows),
            "positive_buy_quote_keys": sum(r["positive_buy_days"] > 0 for r in rows),
            "positive_sell_quote_keys": sum(r["positive_sell_days"] > 0 for r in rows),
            "maturity_cash_brl": sum((r["maturity_cash_brl"] for r in rows), ZERO)}


def compare(stock, cash, quote, opening, closing):
    a = {k[1:]:v for k,v in stock.items() if k[0] == opening}
    b = {k[1:]:v for k,v in stock.items() if k[0] == closing}
    s = {k[1:]:v for k,v in cash["sales"].items() if k[0] == closing}
    e = {k[1:]:v for k,v in cash["early"].items() if k[0] == closing}
    m = {k[1:]:v for k,v in cash["maturity"].items() if k[0] == closing}
    q = {k[1:]:v for k,v in quote.items() if k[0] == closing}
    keys = set(a)|set(b)|set(s)|set(e)|set(m)|set(q)
    rows = []
    for k in sorted(keys):
        op, sale, early, mat, qr = a.get(k), s.get(k), e.get(k), m.get(k), q.get(k)
        row = {"label": k[0], "maturity": k[1], "opening_stock_brl": op[0] if op else None,
               "closing_stock_present": k in b, "opening_quantity": op[1] if op else None,
               "purchase_present": sale is not None, "early_present": early is not None,
               "purchase_cash_brl": sale[0] if sale else ZERO, "early_cash_brl": early[0] if early else ZERO,
               "maturity_cash_brl": mat[0] if mat else ZERO,
               "quote_days": qr[0] if qr else 0, "positive_buy_days": qr[1] if qr else 0,
               "positive_sell_days": qr[2] if qr else 0,
               "state": classify(qr, sale),
               "purchase_qty_intensity_pct": intensity(sale, op[1]) if op else None,
               "early_qty_intensity_pct": intensity(early, op[1]) if op else None}
        rows.append(row)
    states = {state: summarize([r for r in rows if r["state"] == state]) for state in sorted({r["state"] for r in rows})}
    groups = {label: {state: summarize([r for r in rows if r["label"] == label and r["state"] == state])
                     for state in sorted({r["state"] for r in rows if r["label"] == label})}
              for label in sorted({r["label"] for r in rows})}
    totals = summarize(rows)
    for key in ("issue_months", "opening_stock_keys", "opening_stock_brl", "purchase_cash_brl", "early_cash_brl"):
        require(sum(z[key] for z in states.values()) == totals[key], "state coverage " + key)
    return {"month": closing, "totals": totals, "states": states, "by_label": groups,
            "opening_only": [r for r in rows if r["opening_stock_brl"] is not None and not r["closing_stock_present"]],
            "purchases_without_exact_quote": [r for r in rows if r["purchase_cash_brl"] > 0 and r["quote_days"] == 0],
            "quoted_no_purchase_largest_opening": sorted([r for r in rows if r["quote_days"] and not r["purchase_present"]
                and r["opening_stock_brl"] is not None], key=lambda r:r["opening_stock_brl"], reverse=True)[:3],
            "largest_early_quantity_intensity": sorted([r for r in rows if r["early_qty_intensity_pct"] is not None],
                key=lambda r:r["early_qty_intensity_pct"], reverse=True)[:3]}



def renda_alias_sensitivity(stock, cash, quote, opening, closing):
    """One explicit label-only mapping; require exact month and maturity.
    No inferred conversion-to-maturity mapping or general fuzzy matching.
    """
    stock_keys = {k for k in stock if k[0] == opening and k[1] == "tesouro renda+"}
    sales_keys = {k for k in cash["sales"] if k[0] == closing and k[1] == "tesouro renda+"}
    quoted = {k for k in quote if k[0] == closing and k[1] == "tesouro renda+ aposentadoria extra"}
    mapped = {(closing, "tesouro renda+", k[2]): k for k in quoted}
    require(not any(k in quote for k in mapped), "alias collides with exact quote")
    covered = [k for k in sorted(sales_keys) if k in mapped and quote[mapped[k]][1] > 0
               and (opening, k[1], k[2]) in stock_keys]
    unmatched = sorted(sales_keys - set(covered))
    return {"month": closing, "opening_renda_keys": len(stock_keys),
            "renda_purchase_keys": len(sales_keys), "long_label_quote_keys": len(quoted),
            "matched_exact_maturity_keys": len(covered),
            "matched_maturities": [k[2] for k in covered],
            "unmatched_purchase_keys": unmatched,
            "matched_purchase_cash_brl": sum((cash["sales"][k][0] for k in covered), ZERO),
            "remaining_no_exact_quote_purchase_cash_brl": sum((v[0] for k,v in cash["sales"].items()
                if k[0] == closing and k not in quote and k not in covered), ZERO)}


def main():
    with ThreadPoolExecutor(max_workers=2) as ex:
        kinds = ("stock", "sales", "early", "maturity")
        loaded = dict(zip(kinds, ex.map(old["load"], kinds)))
    q, receipt = quotes()
    prev = json.loads((ROOT/"issue-stock-reconciliation-v1/result.json").read_text(encoding="utf-8"))
    receipts = {k:v[1] for k,v in loaded.items()}
    for k,r in receipts.items():
        r["matches_prior"] = r["sha256"] == prev["receipts"][k]["sha256"]
    prev_quotes = json.loads((ROOT/"market-repricing/source-receipt.json").read_text(encoding="utf-8"))
    receipt["matches_prior_repricing"] = receipt["sha256"] == prev_quotes["source"]["csv"]["sha256"]
    stock = loaded["stock"][0]
    cash = {k:loaded[k][0] for k in kinds if k != "stock"}
    months = [compare(stock,cash,q,a,b) for a,b in zip(MONTHS,MONTHS[1:])]
    checks = []
    for p,r in zip(prev["months"], months):
        for current, former in (("opening_stock_brl","opening_stock"),("purchase_cash_brl","sales"),("early_cash_brl","early"),("maturity_cash_brl","maturity")):
            diff = r["totals"][current] - D(p["totals_brl"][former])
            checks.append({"month":r["month"],"metric":current,"difference_brl":diff,"within_cent":abs(diff)<=D(".01")})
    print("RESULT "+json.dumps({"sources":{**receipts,"quotes":receipt},"checks":checks,"months":months,"renda_alias_sensitivity":[renda_alias_sensitivity(stock,cash,q,a,b) for a,b in zip(MONTHS,MONTHS[1:])]},
          default=str,separators=(",",":")),flush=True)


if __name__ == "__main__":
    main()
