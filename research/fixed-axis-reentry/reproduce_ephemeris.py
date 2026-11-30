"""Reproduce the frozen v1 astronomical input, without acquiring market data.

Requires locally permitted Swiss Ephemeris 2.10.03 and exchange-calendars 4.13.1.
No ephemeris engine or kernel is distributed here.
"""
import argparse
import csv
import hashlib
import io
from datetime import datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import exchange_calendars as xc
import swisseph as swe

EXPECTED = "3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05"


def reproduce():
    if swe.version != "2.10.03" or xc.__version__ != "4.13.1":
        raise ValueError("Use the original ephemeris and calendar versions")
    days = xc.get_calendar("BVMF").sessions_in_range("2024-01-02", "2025-12-30")
    zone = ZoneInfo("America/Sao_Paulo")
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(["timestamp", "sun_deg", "moon_deg", "moon_lahiri_deg"])
    for day in days:
        d = day.date()
        early = ("2024-03-11" <= str(d) < "2024-11-04" or
                 "2025-03-10" <= str(d) < "2025-11-03")
        local = datetime.combine(d, time(17 if early else 18), zone)
        utc = local.astimezone(timezone.utc)
        jd = swe.julday(utc.year, utc.month, utc.day,
                        utc.hour + utc.minute / 60, swe.GREG_CAL)
        values = []
        for body, sidereal in [(swe.SUN, False), (swe.MOON, False), (swe.MOON, True)]:
            flags = swe.FLG_MOSEPH | (swe.FLG_SIDEREAL if sidereal else 0)
            pos, actual = swe.calc_ut(jd, body, flags)
            if not actual & swe.FLG_MOSEPH or bool(actual & swe.FLG_SIDEREAL) != sidereal:
                raise ValueError("Unexpected ephemeris flags")
            values.append(f"{pos[0]:.9f}")
        writer.writerow([local.isoformat(), *values])
    data = buffer.getvalue().encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    if len(days) != 501 or digest != EXPECTED:
        raise ValueError(f"Frozen input mismatch: {len(days)} rows, SHA-256 {digest}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = reproduce()
    args.output.write_bytes(data)
    print(f"501 sessions; SHA-256 {EXPECTED}")


if __name__ == "__main__":
    main()
