"""Reproduce timed release chart geometry; external Swiss Ephemeris required.
No dependency is bundled; obey the provider's license in the execution environment.
"""
import json
import math
from pathlib import Path
import sys

import swisseph as s

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'skills/astrofinancial-sensemaking/scripts'))
from house_geometry import classify

LAT, LON = 38.90, -77.04


def asc_check(jd, lat, lon):
    theta = math.radians((s.sidtime(jd)*15+lon)%360)
    phi = math.radians(lat)
    e = math.radians(s.calc_ut(jd, s.ECL_NUT)[0][0])
    a = math.cos(phi)*math.cos(theta)
    b = math.cos(phi)*math.sin(theta)*math.cos(e)+math.sin(phi)*math.sin(e)
    lam = math.atan2(-a,b)
    if -math.sin(theta)*math.cos(lam)+math.cos(theta)*math.cos(e)*math.sin(lam)<0:
        lam += math.pi
    return math.degrees(lam)%360


def replay():
    s.set_sid_mode(s.SIDM_LAHIRI)
    cases, comparisons, horizon = [], 0, 0
    for month, day in [(3,19),(6,18)]:
        for shift in [-15,-5,0,5,15]:
            jd = s.julday(2025,month,day,18)+shift/1440
            for flag, ids in [(0,range(10)),(s.FLG_SIDEREAL,range(7))]:
                cusps, angles = s.houses_ex(jd,LAT,LON,b'W',flag)
                if flag == 0:
                    assert abs((asc_check(jd,LAT,LON)-angles[0]+180)%360-180)<0.001
                    horizon += 1
                positions = {}
                for i in ids:
                    v, returned = s.calc_ut(jd,i,s.FLG_MOSEPH|s.FLG_SPEED|flag)
                    assert returned & s.FLG_MOSEPH
                    assert bool(returned & s.FLG_SIDEREAL) == bool(flag)
                    positions[s.get_planet_name(i)] = v[0]
                w = classify(angles[0],positions)
                assert [h['cusp'] for h in w['houses']]==list(cusps)
                q, qa = s.houses_ex(jd,LAT,LON,b'P',flag)
                p = classify(qa[0],positions,q)
                for reference, result in [(cusps,w),(q,p)]:
                    for body,x in positions.items():
                        expected = next(i+1 for i,c in enumerate(reference) if (x-c)%360 < (reference[(i+1)%12]-c)%360)
                        assert result['placements'][body]['house']==expected
                        comparisons += 1
                cases.append({'month':month,'day':day,'minute_offset':shift,'jd':jd,
                              'frame':'Lahiri' if flag else 'tropical','mc':angles[1],
                              'whole_sign':w,'placidus':p})
    return {'provider':s.version,'location':[LAT,LON],'placement_comparisons':comparisons,
            'horizon_comparisons':horizon,'cases':cases}


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
