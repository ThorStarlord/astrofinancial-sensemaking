# Research protocol and CLI

## Before looking at outcomes

Define exposure, horizon, target, instrument, date range, null, expected direction (if any), data inclusion/exclusion, baseline, holdout boundary, correction family and practical effect threshold. Freeze the experiment and record each attempted specification. Exploratory analysis can suggest hypotheses; confirmation needs a new untouched holdout. Use calendar/regime controls and account for dependence. Slow planetary cycles may have insufficient independent observations.

## Starter inputs

Two CSV files with headers and timezone-aware ISO 8601 timestamps. Market: `timestamp,close`; ephemeris: `timestamp,sun_deg,moon_deg`. Supply one row per completed trading session, identical timestamps in both files, positive finite prices in a consistent price convention, and finite longitudes in [0,360). No missing sessions or duplicates. Validate against exchange calendar externally; the study checks chronology and matching, not calendar coverage. Do not treat adjusted closes as point-in-time features unless justified. The timestamp must represent the session close, not midnight. Use a 24/7 daily cutoff for crypto. No price data is bundled.

Manifest JSON: `{"instrument":"EXAMPLE","market_source":"provider and dataset revision","ephemeris_source":"engine, kernel or dataset revision","coordinate_frame":"geocentric apparent ecliptic of date","price_policy":"consistent adjustment definition","session_calendar":"exchange calendar and timezone","coverage_reviewed":true,"data_class":"real","usage_rights":"permitted research; no redistribution"}`. Use `data_class: synthetic` for simulated inputs. The manifest is an assertion by the data preparer, not independent certification. Reject missing/empty metadata. Hash both input files and manifest in the report.

```bash
python scripts/run_research.py demo --output demo.json
python scripts/run_research.py study --market market.csv --ephemeris ephemeris.csv --manifest manifest.json --output study.json
python scripts/run_research.py ephemeris --market market.csv --kernel /path/to/de440s.bsp --output ephemeris.csv
```

## Model design

At session close t, use return through t, rolling past 20 absolute returns, 5-session momentum, weekday and annual seasonal controls. Target is next observed session log return or its absolute magnitude. Train on earliest 70%, purge one row between train and holdout, and keep final 30% fixed. Compare unconditional mean, finance F, Western W (phase sine/cosine), Vedic V (instantaneous Tithi categorical), WV, F+W, F+V, F+WV. W and V are deterministic representations of the same elongation, not independent astronomical factors. Use fixed ridge penalty 1 with training-only scaling, identical rows, and report held-out MSE. Report paired moving-block bootstrap intervals for F minus F+WV loss for two outcomes, nominal Bonferroni-adjusted 97.5% intervals; exploratory only, block length fixed 10 and not proven adequate. Negative improvement means integrated model worse. Show count and mean next-return difference between new/full crossing sessions and remaining holdout sessions; no inferential claim from that descriptive table. Crossing is detected from consecutive observations and assigned to the first observed session close after crossing; gaps or movement >=180 degrees can invalidate detection. No exact event times from sampled daily rows.

## v0.2 extension

See [workspace protocol](workspace-protocol.md) for normalization, release-time controls, extra baselines, split selection, block sensitivity and targeted multi-horizon event studies. This extends the starter models without changing the original eight model results on identical inputs.

## Limitations

No live trades, strategy backtest, costs, global multi-asset inference, automated macro release acquisition, survivorship correction, automated provider acquisition, or true preregistration implemented. Sample floor (240 usable sessions and 60 holdout) is a software check, not a sufficient statistical power criterion. A viewed holdout is spent; don't relabel as confirmatory. Absolute next-return is a noisy volatility proxy, not an annualized volatility model. Models are not calibrated investment forecasts. Check more robust controls, block length sensitivity, nested walk-forward, multiple-testing family and independent replication before escalating claims. Evidence output is exploratory at most, and synthetic results are software checks only.

## Reuse event-study engines without changing the question

The [pinned Hermetic Alpha implementation](https://github.com/wauputr4/hermetic-alpha-library/tree/ce8d6d169c8188de3592841e1a9f0ddeb32c9a48) has executed event/label/validation tests and a complete synthetic aspect study in a hosted research probe. Prefer its exact timestamp join, reporting and event/label utilities when they match the new inquiry. Its local extrema helper labels tied maxima/minima as extrema; a strict centered-peak definition must exclude ties instead. Forward returns are simple ratios, not log returns. Its ordinary percentile bootstrap resamples individual values and its permutation test uses pooled random relabeling; neither automatically handles dependent market events, overlapping outcomes, or exchangeability violations. Its walk-forward splitter uses adjacent non-overlapping test windows but does not purge label horizons. Apply appropriate dependence-aware methods and predeclare purge/embargo and comparison family. Inspect data acquisition and ephemeris fallback behavior; never allow an upstream synthetic fallback in a real-market study. Preserve frozen research definitions rather than silently substituting a similar upstream calculation.
