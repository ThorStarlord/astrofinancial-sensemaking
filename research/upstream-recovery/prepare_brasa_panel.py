"""Align already-permitted Brasa CSV exports to the frozen v1 ephemeris.

No download, price adjustment, imputation, or permission certification.
Equities: refdate,symbol,close (reviewed adjusted prices for BBAS3/PETR4).
Index: refdate,symbol,close_price (true IBOV closes).
"""
import argparse
import csv
import hashlib
import math
from datetime import date, datetime
from pathlib import Path

FROZEN = "3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05"


def read_prices(path, symbols, column, expected):
    found = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"refdate", "symbol", column}.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: missing required columns")
        for row in reader:
            d = date.fromisoformat(row["refdate"])
            symbol = row["symbol"]
            if d not in expected or symbol not in symbols:
                raise ValueError(f"Unexpected date or symbol: {d} {symbol}; export only the requested rows")
            key = (d, symbol)
            if key in found:
                raise ValueError(f"Duplicate {key}")
            v = float(row[column])
            if not math.isfinite(v) or v <= 0:
                raise ValueError(f"Invalid close at {key}")
            found[key] = row[column]
    missing = [(str(d), s) for d in sorted(expected) for s in symbols if (d, s) not in found]
    if missing:
        raise ValueError(f"Missing {len(missing)} prices; first missing: {missing[:5]}")
    return found


def prepare(equities, index, ephemeris, output):
    if hashlib.sha256(ephemeris.read_bytes()).hexdigest() != FROZEN:
        raise ValueError("Not the frozen v1 astronomical input")
    with ephemeris.open(encoding="utf-8", newline="") as stream:
        timestamps = [r["timestamp"] for r in csv.DictReader(stream)]
    dates = [datetime.fromisoformat(t).date() for t in timestamps]
    if len(dates) != 501 or len(set(dates)) != 501:
        raise ValueError("Expected 501 unique frozen session dates")
    e = read_prices(equities, ("BBAS3", "PETR4"), "close", set(dates))
    i = read_prices(index, ("IBOV",), "close_price", set(dates))
    with output.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["timestamp", "BBAS3", "PETR4", "IBOV"])
        for d, t in zip(dates, timestamps):
            writer.writerow([t, e[d, "BBAS3"], e[d, "PETR4"], i[d, "IBOV"]])
    print("501 complete matched sessions; output SHA-256", hashlib.sha256(output.read_bytes()).hexdigest())
    print("Review data rights, adjustment policies and provenance separately before asserting manifest coverage.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("equities", "index", "ephemeris", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    a = parser.parse_args()
    prepare(a.equities, a.index, a.ephemeris, a.output)


if __name__ == "__main__":
    main()
