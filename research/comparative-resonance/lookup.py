"""Read the retained CVM-qualified candidate atlas by ticker (no network)."""
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ticker")
    a=p.parse_args()
    cat=json.loads((ROOT/"qualified-catalog.json").read_text(encoding="utf-8"))
    audit=json.loads((ROOT/"ticker-audit.json").read_text(encoding="utf-8"))
    ticker=a.ticker.upper()
    if ticker.isdigit(): p.error("All-numeric identifier is not a qualified stock ticker; see ticker audit")
    rows=[x for x in cat["rows"] if x["ticker"]==ticker]
    if len(rows)!=1:
        p.error("Ticker is not a uniquely qualified CVM candidate; see prior Ibovespa atlas and exclusions")
    row=rows[0]
    requested={row["constitution"],row["declared_trading_start"]}-{None}
    charts={}
    parts=sorted((ROOT.parent/"corporate-natal-resonance").glob("charts-*.json"))+sorted(ROOT.glob("wide-charts-*.json"))
    for part in parts:
        chart=json.loads(part.read_text(encoding="utf-8"))
        charts.update({d:chart[d] for d in requested if d in chart})
    if set(charts)!=requested: raise ValueError("Missing retained candidate chart")
    out={"identity":row,"issuer_chart":charts[row["constitution"]],
         "declared_trading_date_chart":charts.get(row["declared_trading_start"]),
         "identifier_class_conflicts":[x for x in audit["class_mismatch"] if x["ticker"]==ticker],
         "warning":"Date-only candidates, not independently verified first trading or market membership. No forecasts."}
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
