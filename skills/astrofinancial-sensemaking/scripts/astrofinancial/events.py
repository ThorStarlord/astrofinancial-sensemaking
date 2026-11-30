"""Explicit session-horizon bridge to the selected Hermetic Alpha primitives."""
import math
from statistics import mean
from ._vendor.hermetic_events import add_forward_returns, summarize_event_study
from .astronomy import crossed, lunar_features

UPSTREAM = 'wauputr4/hermetic-alpha-library@ce8d6d169c8188de3592841e1a9f0ddeb32c9a48'


def describe_events(closes, indexes, horizons=(1, 5, 20)):
    """Nonoverlapping event starts within each horizon; baseline is all eligible rows.

    Upstream's `d` label means observations here, not calendar days. No inference
    is performed: baseline labels overlap and event sets can share information.
    """
    prices = [float(x) for x in closes]
    indexes = list(indexes)
    horizons = tuple(horizons)
    if not prices or any(not math.isfinite(x) or x <= 0 for x in prices):
        raise ValueError('positive finite closes required')
    if not horizons or len(set(horizons)) != len(horizons) or any(type(h) is not int or h < 1 or h >= len(prices) for h in horizons):
        raise ValueError('unique positive integer horizons shorter than series required')
    if any(type(i) is not int or not 0 <= i < len(prices) for i in indexes) or list(indexes) != sorted(set(indexes)):
        raise ValueError('event indexes must be unique, ordered and in range')
    labels = add_forward_returns(prices, horizons)
    result = {}
    for h in horizons:
        eligible = [i for i in indexes if i+h < len(prices)]
        chosen = []
        for i in eligible:
            if not chosen or i >= chosen[-1]+h:
                chosen.append(i)
        k = f'return_{h}d'
        baseline = [r[k] for r in labels if r[k] is not None]
        upstream = summarize_event_study(labels, chosen, h).to_dict()
        # The upstream default baseline includes event observations; make that explicit.
        bmean = mean(baseline)
        result[str(h)] = {**upstream, 'baseline_count':len(baseline),
            'baseline_mean_simple_return':bmean,
            'event_minus_baseline_mean':None if upstream['average_return'] is None else upstream['average_return']-bmean,
            'input_event_count':len(indexes),'eligible_event_count':len(eligible),
            'overlap_excluded':len(eligible)-len(chosen),'tail_excluded':len(indexes)-len(eligible),
            'selected_session_indexes':chosen}
    return result


def lunar_event_report(market_rows, ephemeris_rows, start_index, horizons=(1, 5, 20)):
    """Calculate phase crossings on full inputs, restrict outcomes to held-out rows."""
    if [r[0] for r in market_rows] != [r[0] for r in ephemeris_rows]:
        raise ValueError('market and ephemeris timestamp sets must match exactly')
    if not 1 <= start_index < len(market_rows):
        raise ValueError('invalid holdout start')
    phase = [lunar_features(r[1],r[2])['elongation_deg'] for r in ephemeris_rows]
    closes = [r[1] for r in market_rows[start_index:]]
    summary = {}
    for boundary in (0,90,180,270):
        indexes = [i-start_index for i in range(start_index,len(phase)) if crossed(phase[i-1],phase[i],boundary)]
        summary[str(boundary)] = describe_events(closes,indexes,horizons)
    return {'upstream':UPSTREAM,'return_definition':'simple close[t+h]/close[t]-1; h in sessions',
            'event_definition':'first sampled close after forward phase crossing, not exact time',
            'baseline':'all eligible holdout starts, including events; no causal/inferential comparison',
            'holdout_start':market_rows[start_index][0].isoformat(), 'evidence_status':'descriptive-only',
            'horizons_sessions':list(horizons),'phases':summary}
