# Workspace-qualified v0.2 protocol

## Run offline

Run from skill root (Python 3.11+, NumPy for studies):

```bash
python scripts/run_research.py demo --scenario null --output null.json
python scripts/run_research.py demo --scenario positive --output positive.json
```

Both are simulated controls, not market evidence. Positive injects a known previous-session lunar sine signal into generated log returns. The null has no deliberate lunar effect. The demo clock is not an astronomical ephemeris.

## Normalize permitted market data

Supply `session_date,close` CSV, sorted, one price per session. Choose a calendar supported by the installed optional `exchange-calendars` package, or `24/7` with explicit UTC close cutoff. The calendar package has been exercised locally for XNYS, XNAS, BVMF, XTKS and XBOM; actual international market data availability is unqualified.

```bash
python scripts/run_research.py normalize-market --input dated.csv --calendar XNYS --output market.csv --receipt calendar.json
python scripts/run_research.py normalize-market --input crypto.csv --calendar 24/7 --cutoff 23:59 --output crypto-utc.csv --receipt crypto-calendar.json
```

The receipt validates coverage within the supplied first/last dates and binds output bytes to a session count. It is not a guarantee of dataset authenticity, price adjustment or rights. Install the optional calendar dependency only where permitted; no implicit network fetch is performed.

## Add time-aware controls and lock the split

`controls.csv` has `feature,available_at,value`, e.g. `rate,2020-01-02T13:00:00Z,0.02`. Require at least one known value for each feature strictly before every supplied session close. Duplicate release times per feature and nonfinite values are rejected. Later observations forward-fill only after their declared availability; never label revised final data as originally released. Add nonempty `controls_source` and `controls_policy` to the manifest. Record source vintages and appropriate staleness limits externally (the core does not impose one).

```bash
python scripts/run_research.py study --market market.csv --ephemeris ephemeris.csv --manifest manifest.json --controls controls.csv --split-at 2023-01-05T21:00:00Z --calendar-receipt calendar.json --output study.json
```

All three extra arguments are optional. The split timestamp must match an eligible feature session close. Predeclare split and hypothesis outside the CLI before inspecting the holdout; supplying a timestamp is not proof of preregistration. The original 70% chronological policy remains the default. Retain at least 120 training and 60 holdout rows, 240 total eligible; this is not statistical power certification. Conventional controls enter F, FW, FV and FWV identically, not W/V or price/calendar-only models. Training-only scaling. Output hashes and feature names. Exploratory block intervals now include length 5 and 20 sensitivity alongside 10; do not treat these as additional independent confirmations.

## Geometry from supplied positions

```json
{"timestamp":"2024-01-01T00:00:00Z","source":"synthetic example, not actual ephemeris","coordinate_frame":"geocentric apparent ecliptic of date","tropical_longitudes":{"sun":24,"moon":114,"jupiter":144},"ayanamsha_deg":24,"ayanamsha_convention":"illustrative offset, not verified Lahiri"}
```

```bash
python scripts/run_research.py geometry --input positions.json --orb 3 --output geometry.json
```

The frame is an input assertion. Omit both ayanamsha fields if unknown; the Vedic branch then returns only instantaneous Tithi when Sun/Moon exist. Do not label synthetic or approximate inputs as verified sky positions. See [interpretive methods](interpretive-methods.md).

## Targeted upstream event studies

The study runs selected Hermetic Alpha return-label and event-summary functions on holdout rows at four primary lunar phase crossings (0, 90, 180, 270 degrees) and horizons 1, 5, 20 sessions. Event assignment is the first sampled session close after a crossing, not the astronomical instant. The adapter excludes truncated outcomes and greedily skips overlapping event windows **within a phase/horizon**. Its baseline includes all eligible starts, including events; baseline labels overlap. Report event counts and simple returns, not significance. This differs from the original next-session log-return descriptive crossing table and the regression target. The upstream `d` label means observation count in this interface, not calendar days. Extracted components and original notices remain bundled. A subsequent hosted experiment executed 201 selected tests and the full upstream synthetic event-study example; see [research protocol](research.md) for differences in label and validation semantics. The external package is not a required dependency.

## Astronomy comparison

The repo retains a prior USNO reference JSON, with 17 current UT observations plus older TT/TDT data. `qualify-lunar --reference FILE --output FILE` checks extracted approximate Aryaminus Sun/Moon routines against the `recent` entries only. It deliberately excludes legacy TDT values. It locates crossings near supplied reference times, not a blind forecast. The result is a sampled timing check, not a precision certificate. The Skyfield/JPL adapter remains optional and unexecuted here.
