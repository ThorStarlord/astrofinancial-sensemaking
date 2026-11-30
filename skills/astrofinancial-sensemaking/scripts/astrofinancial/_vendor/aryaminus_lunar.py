"""Sun/Moon subset of Aryaminus Astro, extracted for approximate timing probes.

Source: aryaminus/astro @ 82df4c1c285cb470625373a716bab86c343e4b6e,
skills/astrology/scripts/astro_engine.py, lines 468-529 and 577-593.
Imports consolidated, unused helpers omitted; see ARYAMINUS_LICENSE.txt.
Not a JPL apparent-coordinate ephemeris or the full upstream engine.
"""
import math
from datetime import datetime


def _sin(d): return math.sin(math.radians(d))
def _cos(d): return math.cos(math.radians(d))
def _atan2(y,x): return math.degrees(math.atan2(y,x))
def norm360(x): return x % 360.0

def julian_day(dt_utc: datetime) -> float:
    """JD (UT) from a naive UTC datetime."""
    y, m = dt_utc.year, dt_utc.month
    d = (dt_utc.day + dt_utc.hour/24 + dt_utc.minute/1440
         + dt_utc.second/86400 + dt_utc.microsecond/86400e6)
    if m <= 2:
        y -= 1; m += 12
    a = y // 100
    b = 2 - a + a // 4
    return (math.floor(365.25*(y+4716)) + math.floor(30.6001*(m+1))
            + d + b - 1524.5)

def _kepler(M_deg, e):
    """Solve Kepler's equation E - e·sin E = M. M in deg, e dimensionless.
    Solved in radians (correct Newton derivative), returned in degrees."""
    M = math.radians(norm360(M_deg))
    E = M + e*math.sin(M)*(1 + e*math.cos(M))
    for _ in range(12):
        dE = (E - e*math.sin(E) - M) / (1 - e*math.cos(E))
        E -= dE
        if abs(dE) < 1e-11:
            break
    return math.degrees(E)

def _orbit_xyz(N,i,w,a,e,M):
    """Heliocentric ecliptic rectangular coords from orbital elements (deg)."""
    E = _kepler(M, e)
    xv = a*(_cos(E) - e)
    yv = a*(math.sqrt(1-e*e)*_sin(E))
    v = _atan2(yv, xv)
    r = math.hypot(xv, yv)
    xh = r*(_cos(N)*_cos(v+w) - _sin(N)*_sin(v+w)*_cos(i))
    yh = r*(_sin(N)*_cos(v+w) + _cos(N)*_sin(v+w)*_cos(i))
    zh = r*(_sin(v+w)*_sin(i))
    return xh, yh, zh, r, v

def _sun(d):
    w = 282.9404 + 4.70935e-5*d
    e = 0.016709 - 1.151e-9*d
    M = norm360(356.0470 + 0.9856002585*d)
    E = _kepler(M, e)
    xv = _cos(E) - e
    yv = math.sqrt(1-e*e)*_sin(E)
    v = _atan2(yv, xv)
    r = math.hypot(xv, yv)
    lon = norm360(v + w)
    # geocentric Sun rectangular (ecliptic)
    xs = r*_cos(lon); ys = r*_sin(lon)
    return {"lon":lon, "r":r, "xs":xs, "ys":ys, "M":M, "L":norm360(w+M)}

def _moon_geo_lon(d, sun):
    N = 125.1228 - 0.0529538083*d
    i = 5.1454
    w = 318.0634 + 0.1643573223*d
    a = 60.2666
    e = 0.054900
    M = norm360(115.3654 + 13.0649929509*d)
    xh,yh,zh,r,v = _orbit_xyz(N,i,w,a,e,M)
    lon = norm360(_atan2(yh, xh))
    lat = _atan2(zh, math.hypot(xh,yh))
    # perturbation arguments
    Ls = sun["L"]; Lm = norm360(N+w+M); Ms = sun["M"]; Mm = M
    D = norm360(Lm - Ls); F = norm360(Lm - N)
    dlon = (-1.274*_sin(Mm-2*D) +0.658*_sin(2*D) -0.186*_sin(Ms)
            -0.059*_sin(2*Mm-2*D) -0.057*_sin(Mm-2*D+Ms) +0.053*_sin(Mm+2*D)
            +0.046*_sin(2*D-Ms) +0.041*_sin(Mm-Ms) -0.035*_sin(D)
            -0.031*_sin(Mm+Ms) -0.015*_sin(2*F-2*D) +0.011*_sin(Mm-4*D))
    return norm360(lon + dlon)
