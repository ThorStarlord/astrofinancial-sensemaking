"""Bounded offline comparison against retained upstream JPL values.
Use only the numerical tropical reference rows, not Vedic interpretations.
Does not calculate ayanamsha, speed, or historical corporate birth charts.
Requires Astronomy Engine at the pinned Python source revision.
"""
import json
import sys
from pathlib import Path
import astronomy as a

reference = json.loads(Path(sys.argv[1]).read_text())
rows = []
for p in reference["positions"]:
    # Reference input is UT1 Julian day; use engine UT day offset (not TT).
    t = a.Time(float(p["jd_ut1"]) - 2451545.0)
    body = getattr(a.Body, p["planet"])
    longitude = a.Ecliptic(a.GeoVector(body, t, True)).elon % 360
    error = ((longitude - p["jpl_degrees"] + 180) % 360 - 180) * 3600
    rows.append({"date": p["utc_label"], "body": p["planet"],
                 "error_arcsec": error, "within_60_arcsec": abs(error)<=60,
                 "same_sign": int(longitude//30)==int(p["jpl_degrees"]//30)})
assert len(rows) == 35
print("ASTRONOMY_PROBE", json.dumps({"rows": rows, "count": len(rows),
      "within_60_arcsec": sum(r["within_60_arcsec"] for r in rows),
      "same_sign": sum(r["same_sign"] for r in rows),
      "max_abs_arcsec": max(abs(r["error_arcsec"]) for r in rows)}))
# Report discrepancies without fitting or excluding dates.
