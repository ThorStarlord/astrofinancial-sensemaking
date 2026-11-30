"""Compare a locally permitted Swiss/Moshier installation with retained JPL rows."""
import hashlib
import json
import sys
from pathlib import Path

import swisseph as swe


def compare(reference):
    if swe.version != "2.10.03":
        raise ValueError("Requalify a different Swiss Ephemeris release")
    rows = []
    for p in reference["positions"]:
        result, flags = swe.calc_ut(float(p["jd_ut1"]), getattr(swe, p["planet"].upper()), swe.FLG_MOSEPH)
        if not flags & swe.FLG_MOSEPH or flags & swe.FLG_SIDEREAL:
            raise ValueError("Unexpected ephemeris flags")
        lon = result[0] % 360
        err = ((lon - p["jpl_degrees"] + 180) % 360 - 180) * 3600
        limit = 30 if p["planet"] == "Moon" else 10
        rows.append({"date": p["utc_label"], "body": p["planet"], "error_arcsec": err,
                     "within_tolerance": abs(err) <= limit, "same_sign": int(lon//30)==int(p["jpl_degrees"]//30)})
    if len(rows) != 35:
        raise ValueError("Expected the five seven-body reference epochs")
    return {"engine": swe.version, "rows": rows, "count": len(rows),
            "within_tolerance": sum(r["within_tolerance"] for r in rows),
            "same_sign": sum(r["same_sign"] for r in rows),
            "max_abs_arcsec": max(abs(r["error_arcsec"]) for r in rows)}


if __name__ == "__main__":
    p = Path(sys.argv[1])
    result = compare(json.loads(p.read_text()))
    result["input_sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
    print(json.dumps(result, indent=2))
