"""Date-only sidereal corporate sensitivity and fixed event-house activation."""
from datetime import date, timedelta
import json
from pathlib import Path
import sys

import swisseph as s

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'skills/astrofinancial-sensemaking/scripts'))
from house_geometry import classify, SIGNS, LORDS


def positions(jd, flag, ids):
    result = {}
    for i in ids:
        v, returned = s.calc_ut(jd, i, s.FLG_MOSEPH | flag)
        assert returned & s.FLG_MOSEPH
        assert bool(returned & s.FLG_SIDEREAL) == bool(flag)
        result[s.get_planet_name(i)] = v[0]
    return result


def corporate(y, m, d):
    jd = s.julday(y, m, d, 0)
    observed, stable_edges = {}, None
    special = {'Mars': {4, 7, 8}, 'Jupiter': {5, 7, 9}, 'Saturn': {3, 7, 10}}
    for i in range(121):
        signs = {b: int(v//30) for b, v in positions(jd+i/96, s.FLG_SIDEREAL, range(7)).items()}
        for b, v in signs.items():
            observed.setdefault(b, set()).add(v)
        edges = {(a, b, (v2-v1)%12+1) for a, v1 in signs.items() for b, v2 in signs.items()
                 if a != b and (v2-v1)%12+1 in special.get(a, {7})}
        stable_edges = edges if stable_edges is None else stable_edges & edges
    return {'date': str(date(y,m,d)), 'samples': 121,
            'possible_signs': {b: [SIGNS[v] for v in sorted(vs)] for b, vs in observed.items()},
            'stable_lords': {b: LORDS[next(iter(vs))] for b, vs in observed.items() if len(vs)==1},
            'stable_drishti': sorted(stable_edges), 'houses': None}


def event_activation(flag):
    start, end = date(2025,3,19), date(2025,6,18)
    jd0 = s.julday(2025,3,19,18)
    _, angles = s.houses_ex(jd0,38.90,-77.04,b'W',flag)
    last, changes = {}, []
    for i in range((end-start).days+1):
        at = start+timedelta(days=i)
        p = positions(jd0+i, flag, [s.MERCURY,s.JUPITER,s.SATURN])
        for b, v in classify(angles[0],p)['placements'].items():
            if last.get(b) != v['house']:
                changes.append([str(at),b,v['sign'],v['house']])
                last[b] = v['house']
    return {'frame': 'Lahiri' if flag else 'tropical', 'anchor_ascendant': angles[0],
            'samples': (end-start).days+1, 'initial_and_first_sampled_changes': changes}


if __name__ == '__main__':
    s.set_sid_mode(s.SIDM_LAHIRI)
    print(json.dumps({'provider': s.version, 'corporate': [corporate(1853,8,31),corporate(1954,4,2)],
                      'event_activation': [event_activation(0),event_activation(s.FLG_SIDEREAL)]}, indent=2))
