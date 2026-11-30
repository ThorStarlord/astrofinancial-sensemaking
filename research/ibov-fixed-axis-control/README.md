# Market-wide fixed-axis control — exploratory protocol

Frozen 2026-11-30 before obtaining the complete daily outcomes for this run. Base 13950c725062280c960ab7a5931c36b52d34b7fe. Separate companion to [fixed-axis v1](../fixed-axis-v1/README.md), not a replacement. Historical outcomes are publicly available; this is not confirmatory preregistration. A successful index test cannot establish an equity-specific or ownership-specific effect. A failed index test cannot rule out an equity-specific effect.

- Instrument: true nominal closing Ibovespa index (not BOVA11), Ipeadata daily series GM366_IBVSP366, [official documented query API](https://www.ipea.gov.br/portal/categorias/2-uncategorised/1825-api). Query programmatically using the documented public interface only; retain source metadata, response hash, exact session match, precision and aggregate results, never print/upload/commit raw observations. Do not substitute other index proxies, fill gaps or bypass network restrictions. See [usage terms](https://www.ipeadata.gov.br/iframe_direitouso.aspx); underlying redistribution is not assumed. Use for this bounded private research calculation with attributed aggregate results only. Spot-check published year-end closes (2024 120283.40 and 2025 161125.37, allowing 1 index point for reported precision) before fitting.
- 2024-01-02 through 2025-12-30, exact same 501 sessions and frozen ephemeris bytes (SHA-256 3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05). Require positive finite observations, no duplicate or missing expected dates, no non-null extra dates within interval. No fallback data. Source series may be rounded; report integer proportion and ties; do not call these official tick-exact market extrema.
- Same target indexing, 20-session warmup, strict +/-5-session peaks, absolute log return, 326 training targets, six purged, 143 holdout. Use the original pinned runner from PR #2 merge 156bd716aaea1c3d20fd227986d8f4c4a857ab23 and its helpers; no changes to v1.
- F: same own-return, trailing absolute return and momentum, prior-session index return (now own lagged return), weekday and seasonal features. No separate macro release controls in this bounded comparison. Baseline adds target-time lunar elongation sine/cosine and instantaneous tithi one-hot exactly as v1. Two separate single-indicator models, tropical and Lahiri fixed membership at target close. No tuning or selection on holdout.
- Primary outcomes: strict peak and next-session absolute log return. Four comparisons; reuse conservative v1 99.375% marginal block intervals (10-session circular blocks, 4000 replicates, same seed), Brier loss for clipped ridge peak and MSE for absolute return; 5% relative loss reduction screening threshold retained. Report holdout fixed/nonfixed outcome rates as descriptive direction checks, plus counts for both zodiac frames. Improvement without positive direction does not support the directional hypothesis. No p-value or prediction/trading claim. No separate axis significance tests, no slow-planet fitting.
- Acquisition and computation may run on one bounded network-enabled GitHub Actions branch because local DNS and web retrieval of the API endpoint failed. Only aggregate output and source hashes in the public run, no secrets and no uploaded raw dataset. Separate ephemeral workflow, not a recurring acquisition pipeline. If data cannot be retrieved or coverage fails, retain explicit non-evaluable result, not synthetic replacement.

## Calendar reconciliation before fitting

The [first actual acquisition run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46513632483) successfully retrieved Ipeadata metadata and 506 positive, unique dated observations, and reproduced the exact original 501-session ephemeris. No expected date was missing. The strict calendar gate halted before any model fit or market outcome summary because the source also returned five non-session records: 2024-04-13 (Saturday), 2024-05-01 (Labor Day), 2024-06-15 (Saturday), 2024-11-03 (Sunday), 2025-03-08 (Saturday). The May 1 closure is independently documented in [B3's 2024 calendar](https://www.b3.com.br/pt_br/solucoes/plataformas/puma-trading-system/para-participantes-e-traders/calendario-de-negociacao/) and circular 085/2024-PRE. These dates cannot represent additional B3 cash-equity sessions. Their underlying values and cause have not been investigated.

Outcome-blind input amendment: permit exactly these independently identified non-session dates as exclusions from the index source, preserve all 501 frozen target/session dates, require no missing expected or unreviewed extra date, record excluded dates and count, and keep every outcome, feature, split, threshold and model unchanged. No observations on actual sessions are discarded, no interpolation, no synthetic fallback, no model fitted on the failed first attempt. The amended index-only comparison remains exploratory; v1 itself is unchanged.

## Executed result

[Successful hosted run 46513797487](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46513797487), source revision `259f07162cfca930c241feb153afe93757478f7f`. Retain [exact aggregate output](aggregate-result.json) from job 142183842076, including response, metadata, private input and runner digests. Source response hash identical to failed acquisition; all 501 scheduled sessions recovered, five reviewed extras excluded, two published year-end level checks passed. All index levels are reported as integers; none of the 143 holdout centered windows has an equal-to-center neighboring value. Raw input and temporary files were removed; only aggregate output retained. No independent full market-data validation or macro control set.

| Frame and outcome | Fixed exposure | Other signs | Relative loss reduction |
|---|---:|---:|---:|
| Tropical peaks | 4/51 = 7.843% | 3/92 = 3.261% | -0.225157% |
| Lahiri peaks | 2/41 = 4.878% | 5/102 = 4.902% | +0.106376% |
| Tropical mean absolute log return | 0.676460% | 0.634762% | -0.095764% |
| Lahiri mean absolute log return | 0.543012% | 0.692491% | -0.671074% |

The tropical descriptive direction is positive for both endpoints, but both augmented losses are worse; Lahiri peak loss improvement is tiny and the descriptive direction is negative. Zero of four comparisons reaches the preselected 5% threshold; all four block intervals on absolute loss differences span zero. Only seven strict peaks occurred in the holdout. Interpret as no demonstrated incremental predictive value in this bounded index-only comparison, not proof of no association and not a conclusion about either equity. A market-wide index partly contains the focal companies and does not test the institutional contrast. The baseline uses own price history, calendar, phase and tithi; no independent macroeconomic controls. Do not optimize exposures or select a coordinate convention using these outcomes.

### Reproduction

In a network-enabled authorized research environment with Python 3.11, NumPy 2.3.5, exchange-calendars 4.13.1 and locally permitted pyswisseph 2.10.3.2:

```sh
git worktree add --detach ../astrofinancial-v1 156bd716aaea1c3d20fd227986d8f4c4a857ab23
python research/fixed-axis-reentry/reproduce_ephemeris.py --output /private/ephemeris.csv
python research/ibov-fixed-axis-control/ibov_control.py acquire --output /private/ibov-private.json
python research/ibov-fixed-axis-control/ibov_control.py study --data /private/ibov-private.json --ephemeris /private/ephemeris.csv --old-root ../astrofinancial-v1 --output /private/aggregate.json
```

Source revisions can change. Do not claim exact replay unless input identity/coverage is checked. The branch-specific acquisition workflow is retained in commit `870a45d3d0d5894921a2762bcbac8d456cc5aa90` and the linked runs, not added to canonical recurring CI. The original v1 BBAS3/PETR4 replay is still not evaluable because adjusted equity histories have not been obtained; institutional IBEE/IBEP comparison still requires qualified series and separate design. Do not substitute IBOV for either equity. Preserve the December prospective calendar. The next worthwhile empirical responsibility is actual adjusted equity acquisition, not post-hoc optimization of this index result.
