# Workspace-qualified integration v0.2.0

Scope: local, reproducible development increment. Base `99933bd0ee65baff8f77f331ef58c5ccb220f070` recovered from Git bundle. No full upstream install or production qualification, no live financial provider, no trade execution, no claim of native ChatGPT host verification.

## Results and qualification

| Responsibility | Observed result | Boundary |
|---|---|---|
| Upstream source integration | Hermetic Alpha geometry + simple-return labels and event summaries; Aryaminus analytic Sun/Moon timing | Selected code subsets with pinned notices, not entire upstream packages |
| Astronomy | 17 retained 2024 USNO phase events; mean absolute 3.644 min, max 9.136 min, all within 15 min | Rounded reference times, supplied search neighborhoods; no JPL/Skyfield, longitude, planetary, sidereal or broad range qualification |
| Interpretive methods | Source-linked independent Western mundane and Vedic guidance; supplied-coordinate snapshot | No verified classical edition or fully exercised interpretation engine |
| Market normalization | XNAS historical 1047 dates; XNYS/BVMF/XTKS/XBOM generated price rows with actual library schedules; 24/7 and DST tests | Calendar coverage within supplied range only; no international live market data/provider qualification |
| Conventional controls | Strict before-close release matching, future-release non-interference, explicit chronological split, receipt hash verification | Preparer-supplied vintage/rights; no authenticated macro provider or staleness policy |
| Research | Ten models, four phases x three session horizons, block sensitivity, deterministic null and positive controls | Descriptive events only; no causal inference, no strategy backtest, no confirmatory financial test |
| Historic replay | Same GOOG file hash and spent holdout; all prior eight model losses for both outcomes match within 1e-12 | Prior sample rights/adjustments not qualified; no raw rows distributed |

## Empirical outputs

`research/evidence/v0.2/synthetic-null.json`: 2,606 simulated sessions, 776 holdout rows, FWV relative improvement over F on return -1.58175%, absolute-return -1.93519%; exploratory 97.5% intervals include zero. `synthetic-positive.json`: same dates and seeded noise, injected previous-session phase signal; FWV return improvement +16.96318%, absolute-return +0.71998%; only the return interval excludes zero. This is a software response-to-signal control, not empirical evidence for astrology. `historical-replay.json`: 1,047 GOOG dates, 308 spent holdout rows; returns -2.42294%, absolute-return -0.45566%; all old model metrics reproduced. Original study evidence retained unchanged. Do not regard the GOOG sample as a new test or S&P 500 substitute for confirmation.

## Reproduction

From repo root, set `PYTHONDONTWRITEBYTECODE=1` and optionally `OPENBLAS_NUM_THREADS=1` for consistent environment. Run `python -m unittest discover -s tests -v`. Run both `demo --scenario null` and `demo --scenario positive` with `python skills/astrofinancial-sensemaking/scripts/run_research.py`. Run `qualify-lunar --reference research/evidence/lunar-reference-comparison.json`. For additional command contracts, read the bundled workspace protocol. The historical replay uses the same installed Matplotlib `goog.npz`, `adj_close`, local XNAS calendar and Swiss/Moshier apparent longitudes as the previous receipt. Use only with lawful access; raw rows remain temporary. No external engine is required for the synthetic controls or Aryaminus timing comparison.

## External limits

GitHub connector confirms `ThorStarlord/astrofinancial-sensemaking` now exists and is public with no branches. Local direct git HTTPS cannot resolve github.com; preserve both commits in an importable bundle rather than creating unrelated remote history. No remote commits/PRs, hosted CI or native skill installation. Skyfield and JPL kernel unavailable locally, and no paid or licensed S&P 500 data was acquired. Other upstreams remain at Q1. No sub-agent/independent beneficiary execution established. Full license/dependency closure and data-provider qualification remain outstanding. Next, push the preserved history to the existing remote with authorized Git access, run hosted CI, qualify Skyfield and full Hermetic Alpha in an isolated environment, and obtain permissioned broad-market data with point-in-time factors for a genuinely unseen research test.
