"""House occupation and classical lord relations from supplied chart geometry."""
import argparse
import json
import math

SIGNS = ('Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces')
LORDS = ('Mars', 'Venus', 'Mercury', 'Moon', 'Sun', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Saturn', 'Jupiter')


def degree(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or not 0 <= x < 360:
        raise ValueError('longitude must be finite in [0, 360)')
    return float(x)


def classify(ascendant, positions, cusps=None):
    """Same-frame apparent longitudes; supplied cusps are not independently verified."""
    asc = degree(ascendant)
    if not isinstance(positions, dict) or not positions:
        raise ValueError('supply body longitudes')
    if any(not isinstance(k, str) or not k.strip() for k in positions):
        raise ValueError('invalid body name')
    bodies = {k.strip().title(): degree(v) for k, v in positions.items()}
    if len(bodies) != len(positions):
        raise ValueError('duplicate body names')
    if cusps is None:
        cusps = [(30 * (int(asc // 30) + i)) % 360 for i in range(12)]
        system = 'whole-sign'
    else:
        if not isinstance(cusps, (list, tuple)) or len(cusps) != 12:
            raise ValueError('supply twelve ordered quadrant cusps')
        cusps = [degree(x) for x in cusps]
        if abs((cusps[0] - asc + 180) % 360 - 180) > 1e-6:
            raise ValueError('first quadrant cusp must equal ascendant')
        system = 'supplied-quadrant'
    widths = [(cusps[(i + 1) % 12] - c) % 360 for i, c in enumerate(cusps)]
    if min(widths) <= 0 or not math.isclose(sum(widths), 360, abs_tol=1e-6):
        raise ValueError('cusps must form one nonoverlapping zodiac cycle')
    placed = {}
    for body, value in sorted(bodies.items()):
        h = next(i + 1 for i, c in enumerate(cusps) if (value - c) % 360 < widths[i])
        placed[body] = {'longitude': value, 'sign': SIGNS[int(value // 30)], 'house': h}
    houses = []
    for i, c in enumerate(cusps):
        lord = LORDS[int(c // 30)]
        houses.append({'house': i + 1, 'cusp': c, 'sign': SIGNS[int(c // 30)], 'lord': lord,
                       'lord_house': placed.get(lord, {}).get('house'),
                       'occupants': [b for b, p in placed.items() if p['house'] == i + 1]})
    return {'system': system, 'ascendant': asc, 'placements': placed, 'houses': houses,
            'boundary': 'classification of supplied same-frame geometry; not event-time or ephemeris qualification'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', help='JSON with ascendant, positions, optional cusps; retain provenance externally')
    args = p.parse_args()
    with open(args.input, encoding='utf-8') as f:
        record = json.load(f)
    print(json.dumps(classify(record['ascendant'], record['positions'], record.get('cusps')), indent=2))


if __name__ == '__main__':
    main()
