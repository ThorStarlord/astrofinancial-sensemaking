"""Produce two separate geometric representations from a sourced position snapshot."""
import math
from itertools import combinations
from .astronomy import longitude,lunar_features,western_aspects,sidereal_classification
from .study import timestamp, FRAME


def snapshot(record, orb=3.0):
    if not math.isfinite(orb) or not 0 <= orb <= 15:
        raise ValueError('orb must be finite and between 0 and 15 degrees')
    for key in ('timestamp','source','coordinate_frame'):
        if not isinstance(record.get(key),str) or not record[key].strip():
            raise ValueError(f'missing {key}')
    if record['coordinate_frame']!=FRAME:
        raise ValueError('coordinate frame not supported')
    at=timestamp(record['timestamp'])
    raw=record.get('tropical_longitudes')
    if not isinstance(raw,dict) or not raw or any(not isinstance(k,str) or not k.strip() for k in raw):
        raise ValueError('require body-to-longitude mapping')
    positions={k.lower():longitude(v) for k,v in raw.items()}
    if len(positions)!=len(raw):
        raise ValueError('duplicate body names after normalization')
    western={k:{'tropical_deg':v,'sign_index':min(11,int(v/30))+1} for k,v in sorted(positions.items())}
    aspects=[]
    for a,b in combinations(sorted(positions),2):
        aspects.extend({'body_a':a,'body_b':b,**x} for x in western_aspects(positions[a],positions[b],orb))
    ayan=record.get('ayanamsha_deg'); convention=record.get('ayanamsha_convention')
    if ayan is not None and (not isinstance(convention,str) or not convention.strip()):
        raise ValueError('supplied ayanamsha requires named convention')
    if ayan is None and convention is not None:
        raise ValueError('named convention without value is insufficient')
    vedic={k:sidereal_classification(v,ayan) for k,v in sorted(positions.items())} if ayan is not None else None
    lunar=lunar_features(positions['sun'],positions['moon']) if {'sun','moon'}<=positions.keys() else None
    return {'timestamp':at.isoformat(),'source':record['source'],'coordinate_frame':FRAME,
            'evidence_status':'geometry-from-supplied-positions-only',
            'western':{'positions':western,'major_aspects':aspects,'shared_orb_deg':orb},
            'vedic':{'ayanamsha_convention':convention,'ayanamsha_deg':ayan,'sidereal_positions':vedic,
                     'instantaneous_tithi':None if lunar is None else lunar['tithi']},
            'shared_lunar_geometry':lunar,
            'limitations':['No independent ephemeris verification or exact event timing.','No symbolic interpretation or financial prediction calculated.','Shared orb is a research parameter, not a traditional weighting rule.']}
