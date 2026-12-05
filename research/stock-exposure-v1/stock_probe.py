"""Inspect only the official aggregate stock CSV; never store or emit raw rows."""
import csv
import hashlib
import io
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from urllib.request import Request, urlopen

BASE = "https://www.tesourotransparente.gov.br/ckan/"
PACKAGE = "4d4dac3b-96d2-4011-92c9-ddf7d8392622"
RESOURCE = "650cdc18-0513-4bb1-9222-003ad1c11ac7"


def get(url, cap):
    if not url.startswith(BASE):
        raise ValueError("unexpected source host")
    with urlopen(Request(url, headers={"User-Agent": "AstrofinancialSensemakingResearch/1.0"}), timeout=40) as response:
        data = response.read(cap + 1)
        if response.status != 200 or len(data) > cap:
            raise ValueError("source status/size")
    return data, hashlib.sha256(data).hexdigest()


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().strip().lower()


def money(s):
    s = s.strip()
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    if not re.fullmatch(r"-?\d+(?:\.\d+)?", s):
        raise ValueError("unrecognized numeric format")
    return Decimal(s)


def month(s):
    for fmt in ("%m/%Y", "%m/%y", "%d/%m/%Y", "%Y-%m", "%Y-%m-%d"):
        try:
            return datetime.strptime(s.strip(), fmt).strftime("%Y-%m")
        except ValueError:
            pass
    raise ValueError("unrecognized stock reference month")


def main():
    metadata, metadata_hash = get(BASE + "api/3/action/package_show?id=estoque-do-tesouro-direto", 2_000_000)
    obj = json.loads(metadata)
    p = obj["result"]
    if not obj["success"] or p["id"] != PACKAGE or p["license_id"] != "odc-odbl" or not p["isopen"]:
        raise ValueError("source identity/license")
    rs = [r for r in p["resources"] if r["id"] == RESOURCE and r["format"].upper() == "CSV" and r["state"] == "active"]
    if len(rs) != 1:
        raise ValueError("unexpected resource")
    raw, digest = get(rs[0]["url"], 10_000_000)
    try:
        data = raw.decode("utf-8-sig")
        encoding = "utf-8-sig"
    except UnicodeDecodeError:
        data = raw.decode("latin1")
        encoding = "latin1"
    reader = csv.DictReader(io.StringIO(data), delimiter=";")
    fields = {norm(x): x for x in reader.fieldnames}
    print("SOURCE " + json.dumps({"url": rs[0]["url"], "bytes": len(raw), "sha256": digest,
          "metadata_sha256": metadata_hash, "modified": rs[0].get("last_modified"),
          "license": p["license_id"], "encoding": encoding, "header": reader.fieldnames}), flush=True)
    def field(*aliases):
        matches = [fields[a] for a in aliases if a in fields]
        if len(matches) != 1:
            raise ValueError("missing/ambiguous column " + str(aliases))
        return matches[0]
    t = field("tipo titulo", "tipo de titulo", "titulo")
    maturity = field("vencimento do titulo", "data vencimento", "vencimento", "data de vencimento")
    ref = field("mes estoque", "mes do estoque", "mes de estoque", "mes de referencia")
    pu = field("pu", "preco unitario")
    qty = field("quantidade", "quantidade estoque", "quantidade do estoque")
    value = field("valor estoque", "valor do estoque", "valor")
    dates, keys, flags = Counter(), Counter(), Counter()
    totals = defaultdict(Decimal)
    types = defaultdict(lambda: defaultdict(Decimal))
    residuals = []
    count = 0
    for row in reader:
        count += 1
        m = month(row[ref])
        dates[m] += 1
        if not "2026-06" <= m <= "2026-10":
            continue
        label = norm(row[t])
        mat = datetime.strptime(row[maturity].strip(), "%d/%m/%Y").date().isoformat()
        unit, q, v = money(row[pu]), money(row[qty]), money(row[value])
        keys[(m, label, mat)] += 1
        if unit <= 0 or q < 0 or v < 0:
            flags["nonpositive unit or negative qty/value"] += 1
        residuals.append(abs(unit * q - v))
        totals[m] += v
        types[m][label] += v
    print("RESULT " + json.dumps({"rows": count, "min_month": min(dates), "max_month": max(dates),
        "selected_rows": sum(keys.values()), "duplicate_extra_rows": sum(n-1 for n in keys.values()),
        "flags": dict(flags), "max_pu_qty_residual_brl": str(max(residuals)) if residuals else None,
        "monthly_counts": {m: n for m, n in sorted(dates.items()) if "2026-06" <= m <= "2026-10"},
        "stock_bn": {m: float(v / Decimal(10**9)) for m, v in sorted(totals.items())},
        "type_stock_bn": {m: {k: float(v / Decimal(10**9)) for k,v in sorted(g.items())}
                          for m,g in sorted(types.items())}}), flush=True)
    if not keys or flags or any(v > 1 for v in keys.values()):
        raise ValueError("stock observation qualification incomplete")


if __name__ == "__main__":
    main()
