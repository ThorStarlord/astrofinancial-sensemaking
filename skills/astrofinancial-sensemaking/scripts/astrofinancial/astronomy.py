"""Coordinate transforms; not an ephemeris engine."""
import math


def longitude(value):
    v = float(value)
    if not math.isfinite(v) or not 0 <= v < 360:
        raise ValueError("longitude must be finite and in [0, 360)")
    return v


def lunar_features(sun, moon):
    angle = (longitude(moon) - longitude(sun)) % 360
    # Modulo can round to 360.0 for tiny negative differences.
    angle = angle % 360
    return {"elongation_deg": angle, "phase_sin": math.sin(math.radians(angle)),
            "phase_cos": math.cos(math.radians(angle)),
            "tithi": min(30, int(angle / 12) + 1),
            "paksha": "shukla" if angle < 180 else "krishna"}


def crossed(previous, current, boundary):
    """Detect a forward crossing in (previous, current], not exact event time."""
    step = (current - previous) % 360
    if step >= 180:
        raise ValueError("ambiguous elongation advance: check observation gaps or frame")
    distance = (boundary - previous) % 360
    return 0 < distance <= step


def skyfield_rows(times, kernel):
    """Optional adapter. Require a local kernel; never implicitly fetch a kernel."""
    from pathlib import Path
    from skyfield.api import load, load_file
    from skyfield.framelib import ecliptic_frame
    if not Path(kernel).is_file():
        raise ValueError("local JPL BSP kernel required")
    ts = load.timescale(builtin=True)
    eph = load_file(str(kernel))
    try:
        earth = eph['earth']
        for dt in times:
            at = earth.at(ts.from_datetime(dt))
            sun = at.observe(eph['sun']).apparent().frame_latlon(ecliptic_frame)[1].degrees % 360
            moon = at.observe(eph['moon']).apparent().frame_latlon(ecliptic_frame)[1].degrees % 360
            yield dt, sun, moon
    finally:
        eph.close()


# General coordinate features: calculated from provided positions only.
from ._vendor.hermetic_math import circular_distance, aspect_strength

MAJOR_ASPECTS = {'conjunction':0, 'sextile':60, 'square':90, 'trine':120, 'opposition':180}
NAKSHATRAS = ('Ashwini','Bharani','Krittika','Rohini','Mrigashira','Ardra','Punarvasu','Pushya','Ashlesha','Magha','Purva Phalguni','Uttara Phalguni','Hasta','Chitra','Swati','Vishakha','Anuradha','Jyeshtha','Mula','Purva Ashadha','Uttara Ashadha','Shravana','Dhanishtha','Shatabhisha','Purva Bhadrapada','Uttara Bhadrapada','Revati')


def western_aspects(a,b,max_orb=3.0):
    """Geometric candidates only; shared configurable orb is not a doctrinal rule."""
    a,b = longitude(a),longitude(b)
    if not math.isfinite(max_orb) or not 0 <= max_orb <= 15:
        raise ValueError('orb must be finite and between 0 and 15 degrees')
    distance = circular_distance(a,b)
    return [{'aspect':name,'target_deg':angle,'distance_deg':distance,'orb_deg':abs(distance-angle),
             'strength':aspect_strength(abs(distance-angle),max_orb)}
            for name,angle in MAJOR_ASPECTS.items() if abs(distance-angle)<=max_orb]


def sidereal_classification(tropical, ayanamsha):
    """Equal 27-part nakshatra geometry; ayanamsha is supplied, not calculated."""
    sid = (longitude(tropical)-longitude(ayanamsha)) % 360 % 360
    # Use multiplication by integer count for boundaries; no arbitrary rounding.
    whole = min(107,int(sid*108/360)); n,pada = divmod(whole,4)
    return {'sidereal_deg':sid,'sign_index':min(11,int(sid/30))+1,
            'nakshatra_index':n+1,'nakshatra':NAKSHATRAS[n],'pada':pada+1}
