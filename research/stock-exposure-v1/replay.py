"""Reconcile published rounded stocks/holder counts with retained cash ledgers.

Descriptive accounting comparison, not a market return or individual hazard.
No network or third-party dependencies; no interpolation or absent-row filling.
"""
import json
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = {"selic": ("selic", "reserve"), "inflation": ("ipca", "igpm", "payout"),
          "fixed": ("fixed",)}
KINDS = ("sales", "early", "maturity", "coupon")
BILLION = D("1000000000")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_float=D)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rounded(x, places="0.000001"):
    return float(x.quantize(D(places)))


def build():
    stock = read(HERE / "published-aggregates.json")["sources"]
    flows = read(HERE.parent / "portfolio-allocation" / "monthly.json")
    indexed = {row["period"]: row for row in flows}
    require(len(indexed) == len(flows), "duplicate cash month")
    require([s["period"] for s in stock] ==
            [f"2026-{m:02}" for m in range(6, 11)], "unexpected stock coverage")
    out = []
    for i, s in enumerate(stock):
        month = s["period"]
        f = indexed[month]
        total = D(s["stock_bn"])
        require(total > 0 and 0 < s["active"] <= s["registered"], month + ": denominator")
        require(abs(sum(s["groups_bn"].values()) - total) <= D(".20"),
                month + ": rounded stock groups")
        cash = {k: D(f["total"][k]) / BILLION for k in KINDS}
        net = cash["sales"] - cash["early"] - cash["maturity"] - cash["coupon"]
        require(all(v >= 0 for v in cash.values()), month + ": negative cash")
        require(abs(net - D(f["net_recorded"]) / BILLION) < D(".000001"),
                month + ": cash identity")
        checks = {"sales": cash["sales"] - s["sales_bn"],
                  "redemptions": sum(cash[k] for k in KINDS[1:]) - s["redemption_bn"],
                  "net": net - s["net_bn"]}
        require(all(abs(v) <= D(".00501") for v in checks.values()),
                month + ": publication rounding mismatch")
        row = {"period": month, "stock_bn": float(total), "active": s["active"],
               "registered": s["registered"],
               "stock_per_active_brl": rounded(total * BILLION / s["active"], ".01"),
               "active_pct_registered": rounded(D(100) * s["active"] / s["registered"]),
               "cash_bn": {k: rounded(v) for k, v in cash.items()},
               "net_recorded_bn": rounded(net),
               "publication_difference_bn": {k: rounded(v) for k, v in checks.items()}}
        if i:
            p = stock[i - 1]
            prior = D(p["stock_bn"])
            delta = total - prior
            row.update(delta_stock_bn=rounded(delta),
                       delta_active=s["active"] - p["active"],
                       cash_stock_residual_bn=rounded(delta - net),
                       early_cash_over_prior_stock_pct=rounded(100 * cash["early"] / prior))
            groups = {}
            for k, families in GROUPS.items():
                prior_group = D(p["groups_bn"][k])
                require(prior_group > 0, month + ": group denominator")
                gc = {kind: sum(D(f["cash"][kind][g]) for g in families) / BILLION
                      for kind in KINDS}
                gn = gc["sales"] - sum(gc[kind] for kind in KINDS[1:])
                gd = D(s["groups_bn"][k]) - prior_group
                groups[k] = {"prior_stock_bn": float(prior_group),
                             "stock_delta_bn": rounded(gd),
                             "cash_bn": {kind: rounded(v) for kind, v in gc.items()},
                             "net_recorded_bn": rounded(gn),
                             "cash_stock_residual_bn": rounded(gd - gn),
                             "early_cash_over_prior_stock_pct": rounded(100 * gc["early"] / prior_group)}
            for kind in KINDS:
                require(abs(sum(D(str(g["cash_bn"][kind])) for g in groups.values()) -
                            cash[kind]) < D(".000003"), month + ": group cash support")
            row["groups"] = groups
        out.append(row)
    return out


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
