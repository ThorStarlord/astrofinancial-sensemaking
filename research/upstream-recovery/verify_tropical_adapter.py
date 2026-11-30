"""Compare the actual portable adapter with retained references and three research dates."""
import json
import sys
from pathlib import Path

from calculate_tropical import calculate_snapshot


def error_arcsec(a, b):
    return ((a - b + 180) % 360 - 180) * 3600


def summary(rows):
    return {"rows": rows, "count": len(rows),
            "within_60_arcsec": sum(abs(x["error_arcsec"]) <= 60 for x in rows),
            "same_sign": sum(x["same_sign"] for x in rows),
            "max_abs_arcsec": max(abs(x["error_arcsec"]) for x in rows)}


def row(at, body, actual, reference):
    return {"date": at, "body": body, "error_arcsec": error_arcsec(actual, reference),
            "same_sign": int(actual // 30) == int(reference // 30)}


def main():
    ref = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    receipt = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    snapshots = {}
    rows = []
    for p in ref["positions"]:
        at = p["utc_label"]
        if at not in snapshots:
            snapshots[at] = calculate_snapshot(at)
        actual = snapshots[at]["tropical_longitudes"][p["planet"].lower()]
        rows.append(row(at, p["planet"], actual, p["jpl_degrees"]))
    events = []
    for date, record in receipt["events"].items():
        t = record["tropical"]
        at = t["samples_utc"][1]
        calc = calculate_snapshot(at)
        for name, v in t["bodies"].items():
            events.append(row(at, name, calc["tropical_longitudes"][name.lower()], v["longitude_deg"]))
        # Exercise the actual geometry handoff without requiring numerical model code.
        from astrofinancial.snapshot import snapshot
        geom = snapshot(calc)
        assert len(geom["western"]["positions"]) == 7
        assert geom["vedic"]["sidereal_positions"] is None
    print("ADAPTER_PROBE " + json.dumps({"jpl_utc_approximation": summary(rows),
                                         "historical_moshier_agreement": summary(events)}))
    assert len(rows) == 35 and len(events) == 21
    assert all(abs(r["error_arcsec"]) <= 60 and r["same_sign"] for r in rows + events)
    try:
        calculate_snapshot("2024-03-08T20:30:00")
    except ValueError:
        pass
    else:
        raise AssertionError("Naive timestamp must be rejected")


if __name__ == "__main__":
    main()
