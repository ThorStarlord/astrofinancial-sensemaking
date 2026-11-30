"""Bounded real-market IBOV control. No equity proxy or synthetic fallback."""
import argparse
import csv
import hashlib
import io
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SERIES = "GM366_IBVSP366"
ROOT = "https://www.ipeadata.gov.br/api/odata4/"
EXPECTED_EPHEMERIS = "3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05"
START, END = "2024-01-02", "2025-12-30"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def retrieve(path):
    url = ROOT + path
    req = Request(url, headers={"Accept": "application/json", "User-Agent": "AstrofinancialSensemakingResearch/1.0"})
    with urlopen(req, timeout=35) as response:
        data = response.read(8_000_001)
    if len(data) > 8_000_000:
        raise ValueError("API response exceeds bounded limit")
    payload = json.loads(data)
    if payload.get("@odata.nextLink"):
        raise ValueError("Unexpected pagination; no incomplete data fit")
    return payload, digest(data)


def acquire(output):
    metadata, metadata_hash = retrieve(f"Metadados('{SERIES}')")
    if "value" in metadata:
        if not isinstance(metadata["value"], list) or len(metadata["value"]) != 1:
            raise ValueError("Unexpected series metadata response")
        metadata = metadata["value"][0]
    if metadata.get("SERCODIGO") != SERIES:
        raise ValueError("Series identity mismatch")
    name, period = metadata.get("SERNOME", ""), metadata.get("PERNOME", "")
    if "ibovespa" not in name.lower() or "fechamento" not in name.lower() or "di" not in period.lower():
        raise ValueError("Metadata does not qualify daily closing IBOV")
    query = urlencode({"$filter": "VALDATA ge 2024-01-01T00:00:00-03:00 and VALDATA lt 2026-01-01T00:00:00-03:00"})
    raw, response_hash = retrieve(f"ValoresSerie(SERCODIGO='{SERIES}')?{query}")
    if not isinstance(raw.get("value"), list):
        raise ValueError("Unexpected Ipeadata observations format")
    rows = []
    for row in raw["value"]:
        if row.get("SERCODIGO") != SERIES:
            raise ValueError("Unexpected observation series")
        date = datetime.fromisoformat(row["VALDATA"].replace("Z", "+00:00")).date().isoformat()
        if START <= date <= END:
            if row["VALVALOR"] is not None:
                value = float(row["VALVALOR"])
                if not math.isfinite(value) or value <= 0:
                    raise ValueError("Invalid non-null observation")
                rows.append([date, value])
    if len({r[0] for r in rows}) != len(rows):
        raise ValueError("Duplicate dated observations")
    rows.sort()
    receipt = {
        "series": SERIES, "name": name, "period": period,
        "source": metadata.get("FNTNOME"), "units": metadata.get("UNINOME"),
        "last_source_update": metadata.get("SERATUALIZACAO"),
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "metadata_sha256": metadata_hash, "response_sha256": response_hash,
        "non_null_rows": len(rows), "request": ROOT + f"ValoresSerie(SERCODIGO='{SERIES}')?" + query,
    }
    output.write_text(json.dumps({"provenance": receipt, "rows": rows}), encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False))


def analyze(data, ephemeris, old_root, output):
    sys.path.insert(0, str(old_root / "skills/astrofinancial-sensemaking/scripts"))
    sys.path.insert(0, str(old_root / "research/fixed-axis-v1"))
    import numpy as np
    import fixed_axis_study as v1

    if v1.skill_version != "0.3.1":
        raise ValueError("Use pinned historical skill")
    sky_bytes = ephemeris.read_bytes()
    if digest(sky_bytes) != EXPECTED_EPHEMERIS:
        raise ValueError("Frozen ephemeris bytes differ")
    e = list(csv.DictReader(io.StringIO(sky_bytes.decode("utf-8"))))
    dates = [r["timestamp"][:10] for r in e]
    times = [datetime.fromisoformat(r["timestamp"]) for r in e]
    if len(e) != 501 or times != v1.expected_times():
        raise ValueError("Frozen schedule mismatch")
    inp = json.loads(data.read_text(encoding="utf-8"))
    if inp["provenance"]["series"] != SERIES:
        raise ValueError("Unexpected acquisition source")
    vals = dict(inp["rows"])
    if len(vals) != len(inp["rows"]):
        raise ValueError("Duplicate input dates")
    missing, extra = sorted(set(dates) - vals.keys()), sorted(vals.keys() - set(dates))
    # Independently verified non-session dates from the first acquisition.
    # No outcome-dependent filtering; any new discrepancy remains a hard failure.
    reviewed_extras = {"2024-04-13", "2024-05-01", "2024-06-15",
                       "2024-11-03", "2025-03-08"}
    if missing or set(extra) - reviewed_extras:
        raise ValueError(f"Session mismatch: missing {missing}; extra {extra}")
    for date, ref in [("2024-12-30", 120283.40), ("2025-12-30", 161125.37)]:
        if abs(vals[date] - ref) > 1:
            raise ValueError(f"Year-end reference mismatch: {date}")
    p = np.array([vals[d] for d in dates])
    if not np.isfinite(p).all() or (p <= 0).any():
        raise ValueError("Invalid index levels")
    sky = np.array([[float(r[k]) for k in ("sun_deg", "moon_deg", "moon_lahiri_deg")] for r in e])
    ret = np.diff(np.log(p), prepend=np.nan)
    rows = np.arange(20, len(p) - 6)
    targets = rows + 1
    split = int(.7 * len(rows))
    train, hold = slice(None, split - 6), slice(split, None)
    assert (len(rows), split - 6, len(rows) - split) == (475, 326, 143)
    assert rows[split - 7] + 6 < rows[split]
    year = np.array([2 * math.pi * (times[i].timetuple().tm_yday - 1) / 365.2425 for i in rows])
    f = np.column_stack([
        ret[rows], [np.abs(ret[i-19:i+1]).mean() for i in rows],
        [ret[i-4:i+1].sum() for i in rows], ret[rows-1],
        *[[float(times[i].weekday() == d) for i in rows] for d in range(4)],
        np.sin(year), np.cos(year),
    ])
    base = np.column_stack([f, v1.phase_features(sky[:, 0], sky[:, 1])[targets]])
    peaks = np.array([v1.extremum(p, j)[0] for j in targets])
    outcomes = {"peak": peaks, "absolute_return": np.abs(ret[targets])}
    result = {}
    for frame, k in (("tropical", 1), ("lahiri", 2)):
        mode = v1.modality(sky[targets, k])
        fixed = (mode == 1).astype(float)
        assert int(fixed[hold].sum()) == {"tropical": 51, "lahiri": 41}[frame]
        result[frame] = {}
        for name, y in outcomes.items():
            record = v1.compare(base, fixed, y, train, hold, name == "peak")
            for label, mask in (("fixed", fixed[hold] == 1), ("nonfixed", fixed[hold] == 0)):
                record[label] = {"n": int(mask.sum()), "mean": float(y[hold][mask].mean())}
                if name == "peak":
                    record[label]["peak_count"] = int(y[hold][mask].sum())
            record["positive_direction"] = record["fixed"]["mean"] > record["nonfixed"]["mean"]
            result[frame][name] = record
    report = {
        "protocol": "market-wide-fixed-axis-control", "instrument": "IBOV",
        "evidence_status": "exploratory-only",
        "source": inp["provenance"], "ephemeris_sha256": EXPECTED_EPHEMERIS,
        "market_private_sha256": digest(data.read_bytes()),
        "runner_sha256": digest(Path(__file__).read_bytes()),
        "historical_helper_sha256": digest(Path(v1.__file__).read_bytes()),
        "versions": {"skill": v1.skill_version, "numpy": np.__version__, "calendar": v1.xc.__version__},
        "coverage": {"sessions": len(p), "training": 326, "purged": 6, "holdout": 143,
                     "first": dates[0], "last": dates[-1], "year_end_reference_checks": 2,
                     "excluded_non_session_dates": extra,
                     "source_non_null_rows": len(vals),
                     "integer_levels": int(np.sum(p == np.round(p))),
                     "holdout_equal_neighbor_windows": int(sum(
                         (p[j] == np.r_[p[j-5:j], p[j+1:j+6]]).any() for j in targets[hold]))},
        "holdout_peaks": int(peaks[hold].sum()),
        "results": result,
        "limits": ["Historical exploratory index-only comparison; no independent replication.",
                   "No external macro controls. No inference about equities, ownership or trade decisions.",
                   "Index precision may affect strict extrema. Shared geometry is not independent evidence."],
    }
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, allow_nan=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    fetch = subs.add_parser("acquire")
    fetch.add_argument("--output", type=Path, required=True)
    run = subs.add_parser("study")
    for key in ("data", "ephemeris", "old-root", "output"):
        run.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    if args.action == "acquire":
        acquire(args.output)
    else:
        analyze(args.data, args.ephemeris, args.old_root.resolve(), args.output)


if __name__ == "__main__":
    main()
