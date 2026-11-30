"""Optional pinned Astronomy Engine snapshot; no downloads or sidereal inference."""
import argparse
import hashlib
import inspect
import json
import math
from datetime import datetime, timezone
from pathlib import Path

REVISION = "865d3da7d8112bbc7911238052c6af4aaf877181"
ENGINE_BLOB = "1a48fdf620540df22fcf421d0df0c2c016999e52"
BODIES = ("Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn")


def calculate_snapshot(timestamp):
    dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("Provide a timezone-aware timestamp, not an assumed event time")
    dt = dt.astimezone(timezone.utc)
    try:
        import astronomy as a
    except ImportError as exc:
        raise RuntimeError("Install the reviewed optional Astronomy Engine separately; no network fallback") from exc
    source = Path(inspect.getsourcefile(a.GeoVector)).read_bytes()
    # Check the committed LF source, independent of checkout newline conversion.
    normalized = source.replace(b"\r\n", b"\n")
    blob = hashlib.sha1(f"blob {len(normalized)}\0".encode() + normalized).hexdigest()
    if blob != ENGINE_BLOB:
        raise ValueError("Astronomy Engine module differs from the sampled reference revision; requalify it first")
    # UTC is used as an approximation to UT1; no externally sourced DUT1.
    time = a.Time.Make(dt.year, dt.month, dt.day, dt.hour, dt.minute,
                       dt.second + dt.microsecond / 1_000_000)
    longitudes = {}
    for name in BODIES:
        lon = a.Ecliptic(a.GeoVector(getattr(a.Body, name), time, True)).elon % 360
        if not math.isfinite(lon):
            raise ValueError(f"Invalid longitude for {name}")
        longitudes[name.lower()] = lon
    return {
        "timestamp": dt.isoformat(),
        "source": f"Astronomy Engine Python source {REVISION}; normalized module blob {blob}",
        "coordinate_frame": "geocentric apparent ecliptic of date",
        "tropical_longitudes": longitudes,
        "provenance": {
            "engine_revision": REVISION,
            "module_git_blob_lf": blob,
            "module_raw_sha256": hashlib.sha256(source).hexdigest(),
            "time_convention": "UTC calendar input treated as UT; no independent DUT1 correction",
            "reference_scope": "Five retained JPL tropical longitude epochs in 1900-2026; 60 arcsec comparison screen, not a global uncertainty bound",
            "near_sign_boundary_60_arcsec": [name for name, lon in longitudes.items()
                if min(lon % 30, 30 - lon % 30) <= 1 / 60],
            "limitations": ["No Lahiri or other ayanamsha calculation", "No velocities, houses or exact event-time inference",
                            "Outside sampled epochs and near boundaries, obtain appropriate reference checks before relying on classifications"]
        }
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timestamp", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    record = calculate_snapshot(args.timestamp)
    args.output.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
