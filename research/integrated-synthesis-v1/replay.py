"""Reproduce the retained seven-event alignment; no network or fit."""
import json
from pathlib import Path

RESEARCH = Path(__file__).resolve().parents[1]
SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra",
         "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")


def load(path):
    return json.loads((RESEARCH / path).read_text(encoding="utf-8"))


def by_number(rows):
    indexed = {r["number"]: r for r in rows}
    if len(indexed) != len(rows):
        raise ValueError("duplicate meeting")
    return indexed


def check(condition, message):
    if not condition:
        raise ValueError(message)


def build():
    geometry = by_number(load("expectation-revision/geometry-result.json")["analysis"]["rows"])
    expectations = by_number(load("expectation-revision/event-rows.json"))
    yields = by_number(load("market-repricing/event-rows.json"))
    allocations = by_number(load("portfolio-allocation/event-rows.json"))
    check(set(geometry) == set(range(276, 283)), "unexpected geometry support")
    result = []
    for n in sorted(geometry):
        g, a, b, c = geometry[n], expectations[n], yields[n], allocations[n]
        base0, base1 = a["bases"]["0"], a["bases"]["1"]
        dates = a["reference_dates"]
        check(c["eligible"] and a["decision_date"] == b["date"] == c["date"]
              == g["reference"][:10], f"{n}: identity/coverage")
        check(len(c["before_dates"]) == len(c["after_dates"]) == 5
              and c["before_dates"][0] == dates["p5"]
              and c["before_dates"][-1] == dates["p1"]
              and c["after_dates"][0] == dates["a1"]
              and c["after_dates"][-1] == dates["a5"], f"{n}: cash window")
        check(b["discrepancy_bp"] == c["discrepancy_bp"] == base0["discrepancy_bp"]
              and b["next_revision_a5_pp"] == base0["revisions"]["a5"]["median_pp"]
              and c["short_yield_bp"] == b["short"]["after_bp"]
              and c["long_yield_bp"] == b["long"]["after_bp"], f"{n}: shared fields")
        def classify(frame):
            check(all(0 <= v < 360 for v in frame.values()), f"{n}: longitude")
            return {k: SIGNS[int(v // 30)] for k, v in frame.items()}
        result.append(dict(
            number=n, date=b["date"], direction=a["direction"], target_pct=a["target_pct"],
            base0_discrepancy_bp=base0["discrepancy_bp"],
            base1_discrepancy_bp=base1["discrepancy_bp"],
            base0_next_a5_revision_pp=base0["revisions"]["a5"]["median_pp"],
            base1_next_a5_revision_pp=base1["revisions"]["a5"]["median_pp"],
            short_yield_bp=b["short"]["after_bp"], long_yield_bp=b["long"]["after_bp"],
            voluntary_net_change_scaled_pp=round(c["net_change_scaled"], 6),
            western_signs=classify(g["western"]), vedic_signs=classify(g["vedic"]),
            mercury_saturn_angle_deg=round(g["mercury_saturn_angle"], 6),
            western_hard_6deg=g["hard_6deg"],
            vedic_saturn_to_mercury=g["saturn_to_mercury"],
            vedic_saturn_to_moon=g["saturn_to_moon"]))
    return result


if __name__ == "__main__":
    rows = build()
    check(rows == load("integrated-synthesis-v1/crosswalk.json"), "retained crosswalk mismatch")
    print(f"{len(rows)} meeting crosswalk rows reproduced; no new source authentication")
