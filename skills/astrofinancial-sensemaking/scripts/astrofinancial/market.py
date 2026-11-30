"""Normalize a complete local session-date series against an explicit calendar."""
import csv
import math
import re
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path


def normalize_sessions(path, calendar, cutoff=None):
    """Return UTC closes and coverage receipt. Never acquire or redistribute data."""
    with Path(path).open(newline='',encoding='utf-8-sig') as f:
        r=csv.DictReader(f)
        if not {'session_date','close'}.issubset(r.fieldnames or []):
            raise ValueError('require session_date,close')
        values=[(date.fromisoformat(x['session_date']),float(x['close'])) for x in r]
    if not values or any(b[0]<=a[0] for a,b in zip(values,values[1:])):
        raise ValueError('unique increasing session dates required')
    if any(not math.isfinite(v) or v<=0 for _,v in values):
        raise ValueError('positive finite close required')
    first,last=values[0][0],values[-1][0]
    if calendar=='24/7':
        if not cutoff or re.fullmatch(r'[0-9]{2}:[0-9]{2}',cutoff) is None:
            raise ValueError('24/7 requires explicit UTC cutoff HH:MM')
        clock=time.fromisoformat(cutoff)
        if clock.tzinfo is not None or clock.second or clock.microsecond:
            raise ValueError('cutoff must be HH:MM UTC')
        days=[first+timedelta(days=i) for i in range((last-first).days+1)]
        closes=[datetime.combine(day,clock,timezone.utc) for day in days]
        provider='continuous-utc-calendar'
    else:
        if cutoff is not None:
            raise ValueError('exchange session close determined by calendar; no cutoff override')
        import exchange_calendars as xc
        cal=xc.get_calendar(calendar,start=first.isoformat(),end=(last+timedelta(days=1)).isoformat())
        sessions=cal.sessions_in_range(first.isoformat(),last.isoformat())
        days=[s.date() for s in sessions]
        closes=[cal.session_close(s).to_pydatetime().astimezone(timezone.utc) for s in sessions]
        provider=f'exchange_calendars {xc.__version__}'
    actual=[d for d,_ in values]
    if actual!=days:
        missing=sorted(set(days)-set(actual)); extra=sorted(set(actual)-set(days))
        raise ValueError(f'calendar mismatch: missing {len(missing)} {missing[:3]}, unexpected {len(extra)} {extra[:3]}')
    return [(t.isoformat(),v) for t,(_,v) in zip(closes,values)], {
        'calendar':calendar,'provider':provider,'utc_cutoff':cutoff,'first_session':str(first),
        'last_session':str(last),'matched_sessions':len(values),
        'scope':'exact session coverage within supplied date range; not price quality, timestamp authenticity, historical vintage or usage rights'}
