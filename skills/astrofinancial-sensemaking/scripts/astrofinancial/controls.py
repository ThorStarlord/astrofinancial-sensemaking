"""Strict release-time alignment for optional conventional financial controls."""
import csv
import math
from bisect import bisect_left
from pathlib import Path


def align_controls(path, times, parse_timestamp):
    series={}
    with Path(path).open(newline='',encoding='utf-8-sig') as f:
        r=csv.DictReader(f)
        if not {'feature','available_at','value'}.issubset(r.fieldnames or []):
            raise ValueError('control CSV requires feature,available_at,value')
        for row in r:
            name=row['feature'].strip(); at=parse_timestamp(row['available_at']); value=float(row['value'])
            if not name or not math.isfinite(value):
                raise ValueError('control feature name and finite value required')
            series.setdefault(name,[]).append((at,value))
    if not series:
        raise ValueError('empty controls')
    names=sorted(series)
    by_name=[]
    for name in names:
        pairs=sorted(series[name]); ats=[a for a,_ in pairs]
        if len(set(ats))!=len(ats):
            raise ValueError(f'duplicate release time: {name}')
        aligned=[]
        for t in times:
            # Strictly before session close; a same-instant release is conservatively deferred.
            i=bisect_left(ats,t)-1
            if i<0:
                raise ValueError(f'no earlier release for {name} at {t.isoformat()}')
            aligned.append(pairs[i][1])
        by_name.append(aligned)
    return names,[list(x) for x in zip(*by_name)]
