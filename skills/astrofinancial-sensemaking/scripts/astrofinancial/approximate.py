"""Reference-limited approximate phase timing; never masquerade as apparent JPL coordinates."""
from datetime import timedelta, timezone
from ._vendor.aryaminus_lunar import julian_day, _sun, _moon_geo_lon
from .astronomy import lunar_features

SOURCE='aryaminus/astro@82df4c1c285cb470625373a716bab86c343e4b6e (extracted analytic Sun/Moon functions)'
FRAME='approximate geocentric ecliptic (analytical; not verified apparent ecliptic of date)'


def coordinates(at):
    if at.tzinfo is None or at.utcoffset() is None:
        raise ValueError('timezone-aware UTC-convertible datetime required')
    utc=at.astimezone(timezone.utc).replace(tzinfo=None)
    d=julian_day(utc)-2451543.5
    sun=_sun(d)
    return sun['lon'],_moon_geo_lon(d,sun)


def signed_error(at, phase):
    a=lunar_features(*coordinates(at))['elongation_deg']
    return (a-phase+180)%360-180


def crossing_near(reference, phase):
    """Locate a nearby phase within +/- six hours; reference probe, not discovery."""
    if phase not in (0,90,180,270):
        raise ValueError('primary phase required')
    lo=reference-timedelta(hours=6); hi=reference+timedelta(hours=6)
    if not signed_error(lo,phase)<0<signed_error(hi,phase):
        raise ValueError('no bracketed crossing near supplied reference')
    for _ in range(30):
        mid=lo+(hi-lo)/2
        if signed_error(mid,phase)<0: lo=mid
        else: hi=mid
    return lo+(hi-lo)/2


def compare_reference(record):
    from .study import timestamp
    from statistics import mean
    rows=[]
    # Historical TDT reference rows are deliberately excluded; this engine takes UT.
    for r in record['recent']:
        text=r['reference_utc']
        at=timestamp(text if text.endswith('Z') or '+' in text else text+'+00:00')
        phase=r['phase_deg']; estimated=crossing_near(at,phase)
        rows.append({'reference_utc':at.isoformat(),'phase_deg':phase,
                     'estimated_utc':estimated.isoformat(),
                     'angle_error_deg':signed_error(at,phase),
                     'timing_error_minutes':(estimated-at).total_seconds()/60})
    if not rows:
        raise ValueError('empty reference set')
    errors=[abs(x['timing_error_minutes']) for x in rows]
    return {'source':SOURCE,'coordinate_frame':FRAME,'reference_urls':record['reference_current'],
            'count':len(rows),'mean_absolute_error_minutes':mean(errors),
            'max_absolute_error_minutes':max(errors),'within_15_minutes':sum(x<=15 for x in errors),
            'rows':rows,
            'reference_start_utc':min(row['reference_utc'] for row in rows),
            'reference_end_utc':max(row['reference_utc'] for row in rows),
            'scope':'Supplied UT primary-phase reference observations only; no general timing, longitude, sidereal, market, or JPL qualification. Legacy TDT excluded.'}
