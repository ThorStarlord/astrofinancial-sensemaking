"""Descriptive fixed-axis exposure audit, using supplied coordinates only."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime
from pathlib import Path

BODIES = ('moon', 'sun', 'jupiter', 'saturn')
FRAMES = ('tropical', 'lahiri')
AXES = {1: 'taurus-scorpio', 7: 'taurus-scorpio', 4: 'leo-aquarius', 10: 'leo-aquarius'}


def fixed_axis(deg):
    if not math.isfinite(deg) or not 0 <= deg < 360:
        raise ValueError('longitude must be finite and in [0,360)')
    return AXES.get(int(deg // 30))


def classify(positions):
    axes = {b: fixed_axis(positions[b]) for b in BODIES}
    moon = axes['moon']
    cyc = moon is not None and moon == axes['sun']
    structural = [b for b in ('jupiter', 'saturn') if moon is not None and moon == axes[b]]
    category = ('nonfixed' if moon is None else 'both' if cyc and structural else 'cyclical-only' if cyc else 'structural-only' if structural else 'fixed-only')
    distance = abs((positions['moon'] - 45 + 45) % 90 - 45)
    return {'axis': moon, 'sun_axis': axes['sun'], 'jupiter_axis': axes['jupiter'], 'saturn_axis': axes['saturn'], 'cyclical': cyc, 'structural_bodies': structural, 'category': category, 'midpoint_5deg': moon is not None and distance <= 5}


def audit(path):
    path = Path(path)
    rows = []
    previous = None
    with path.open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            t = datetime.fromisoformat(row['timestamp'])
            if t.utcoffset() is None or previous is not None and t <= previous:
                raise ValueError('timestamps must be timezone-aware and strictly increasing')
            previous = t
            item = {'timestamp': t.isoformat()}
            for frame in FRAMES:
                item[frame] = classify({b: float(row[f'{b}_{frame}_deg']) for b in BODIES})
            rows.append(item)
    if not rows:
        raise ValueError('empty input')
    summaries = {}
    for frame in FRAMES:
        rr = [row[frame] for row in rows]
        counts = Counter(r['category'] for r in rr)
        def runs(values):
            return sum(x and (i == 0 or not values[i-1]) for i, x in enumerate(values))
        summaries[frame] = {'categories': dict(counts), 'axes': dict(Counter(r['axis'] or 'nonfixed' for r in rr)), 'midpoint_5deg': sum(r['midpoint_5deg'] for r in rr), 'jupiter_fixed_sessions': sum(r['jupiter_axis'] is not None for r in rr), 'saturn_fixed_sessions': sum(r['saturn_axis'] is not None for r in rr), 'same_axis_jupiter_sessions': sum('jupiter' in r['structural_bodies'] for r in rr), 'same_axis_saturn_sessions': sum('saturn' in r['structural_bodies'] for r in rr), 'structural_regime_changes': sum((a['jupiter_axis'], a['saturn_axis']) != (b['jupiter_axis'], b['saturn_axis']) for a,b in zip(rr,rr[1:])), 'category_run_counts': {c: runs([r['category'] == c for r in rr]) for c in counts}}
    return {'input_sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'sessions': len(rows), 'summary': summaries, 'rows': rows, 'scope': 'Astronomy exposure audit only; no market observations, no evidence of price association. Runs count adjacent sessions, not independent events.'}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--positions', required=True)
    p.add_argument('--output', required=True)
    args = p.parse_args()
    Path(args.output).write_text(json.dumps(audit(args.positions), indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
