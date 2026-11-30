# Fixed-axis v1: empirical re-entry and exposure discrimination

2026-11-30; canonical base `9c8cca717e29b94bd1eec680dc246cbf732600d7`. Resume [v1](../fixed-axis-v1/README.md), [corporate-axis feasibility](../corporate-axis-v1/README.md), [comparative interpretation](../corporate-anchor-inquiry/README.md) and [institutional transmission](../institutional-transmission/README.md). PRs #4–#6 are merged; [canonical v0.4.1 run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46510069217) has five successful jobs. The research goal remains a real historical replay, not additional generic infrastructure or reinterpretation of the frozen study.

## Executed input recovery

The original private astronomical CSV has been regenerated locally, with the same Swiss Ephemeris 2.10.03 Moshier and Lahiri flags, exchange-calendars 4.13.1 and scheduled B3 close-time regimes. NumPy 2.3.5 was available for the descriptive audit. The 501 data rows span 2024-01-02 18:00 through 2025-12-30 18:00 Sao Paulo time. Both the initial transient reproduction and the retained [script](reproduce_ephemeris.py) generated identical bytes and matched the original [receipt](../fixed-axis-v1/astronomy-receipt.json):

`3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05`

Use a locally permitted installation of the named optional engine and calendar; the engine and kernels are not included or redistributed. No raw market or astronomical data committed. The script intentionally refuses mismatching versions or bytes, rather than silently replacing the historical input. Its locally executed Git blob is `1956edb929209daf374e68ef00fb366c32f58ba0`. It does not establish independent ephemeris accuracy or market-calendar completeness; inherit the original receipt limitations.

```sh
python research/fixed-axis-reentry/reproduce_ephemeris.py --output /private/ephemeris-2024-2025.csv
```

## New outcome-blind exposure audit

Question: can the frozen v1 sample distinguish generic tropical and Lahiri fixed-sign exposures, in contrast to the sparse exclusive corporate-contact comparison? This is a descriptive astronomical feasibility audit, not an estimate of market associations. Use the regenerated CSV, zero-based target indices from the unchanged v1 runner: feature indices 20 through 494 inclusive; targets feature + 1; earliest 70% of 475 eligible rows, purge six, 326 training targets, 143 holdout targets. No price outcomes were obtained or inspected. Fixed sign is floor(longitude/30) modulo 3 equal to 1; Taurus–Scorpio uses sign indices 1,7 and Leo–Aquarius 4,10. Count same-date flags, not independent samples of stocks.

| Partition | Both fixed | Tropical only | Lahiri only | Neither | Pearson phi |
|---|---:|---:|---:|---:|---:|
| All 501 sessions | 33 | 144 | 129 | 195 | -0.21634 |
| 326 training targets | 24 | 92 | 93 | 117 | -0.23551 |
| 143 holdout targets | 9 | 42 | 32 | 60 | -0.18150 |

Holdout target dates 2025-06-02 to 2025-12-19 inclusive. Axis counts:

| Frame | Taurus | Leo | Scorpio | Aquarius | Taurus–Scorpio | Leo–Aquarius |
|---|---:|---:|---:|---:|---:|---:|
| Tropical | 11 | 14 | 15 | 11 | 26 | 25 |
| Lahiri | 9 | 13 | 11 | 8 | 20 | 21 |

Each frame has 26 runs of consecutive fixed-exposed holdout trading sessions (a new run starts at a false-to-true transition or at the first included target if true), maximum run length 3. Two tropical and four Lahiri holdout positions fall within 0.1 degree of a sign boundary. A run is not an independence certificate. Count of holdout sessions in tropical elongation quadrants [0,90), [90,180), [180,270), [270,360): 34,39,33,37; their tropical fixed counts 14,13,12,12, and Lahiri fixed counts 7,11,11,12. Both exposures appear across all four phase quadrants, but these counts do not demonstrate independence from phase, calendar or financial features.

74 exclusive sessions motivate comparing conventions in the existing separate v1 models; they do not warrant pooling Western and Vedic interpretations or selecting a winning coordinate system. The individual axes have only 20–26 holdout exposures per frame before counting peaks. Do not split the primary family or optimize thresholds on the frozen holdout. A fresh separately specified inquiry could compare persistence, reversal or the two axes if outcome support warrants. No market outcome, probability, p-value, power result or predictive claim follows.

## Recover the original executable study, not a new model

The v1 runner enforces skill version 0.3.1. Its actual canonical integration is [PR #2 merge commit](https://github.com/ThorStarlord/astrofinancial-sensemaking/commit/156bd716aaea1c3d20fd227986d8f4c4a857ab23). Direct connector inspection confirms the old runner blob `4d340be22c8b09fcaa308b11131a11ffc65b90c3` and version blob `559a1108040d76ac9b6a7d5e8d52f3f8f2e5b0b5`; study and controls blobs `e6d04aed193a8a44cd2b4189494467665062cdf8` and `5fa1f687f17c909788adec07f36ec5ae6f62aeaf`. Main is now 0.4.1. Preserve both current skill and historical protocol; no weakening of the version guard. Local Git DNS failed, so the historical checkout and actual market runner were not executed in this episode. Once private qualified inputs exist, on a network-enabled host:

```sh
git worktree add --detach ../astrofinancial-v1 156bd716aaea1c3d20fd227986d8f4c4a857ab23
cd ../astrofinancial-v1
export PYTHONPATH=skills/astrofinancial-sensemaking/scripts
python research/fixed-axis-v1/fixed_axis_study.py study --market /private/market.csv --ephemeris /private/ephemeris-2024-2025.csv --manifest /private/manifest.json --output /private/study.json
```

Use the original dependency versions and the v1 manifest template; add `--controls /private/controls.csv` only after release-time qualification. PowerShell users can set `$env:PYTHONPATH = "skills/astrofinancial-sensemaking/scripts"`. No fake manifest or forward filling. A missing financial-control series limits the interpretation even when an unaugmented replay becomes possible.

## Financial inputs and a new comparative opportunity

- The exchange provides a [daily closing Ibovespa statistics page](https://sistemaswebb3-listados.b3.com.br/indexStatisticsPage/daily-evolution/IBOV?language=pt-br) with a selected-year download. This is a concrete candidate for the true IBOV benchmark instead of an ETF proxy, via an authorized manual export. No index rows were collected. B3's [historical-equities notice](https://www.b3.com.br/main.jsp?doui_processActionId=setLocaleProcessAction&locale=pt_BR&lumA=1&lumII=2C9E0371634B781701634B7C27111B5F&lumPageId=8A6A8C244DE7C289014DE80C873C130E) prohibits automated collection and describes unadjusted cash-equity data; public availability does not license automated research use. Verify relevant rights and actual file coverage before import. No attempt to bypass that restriction.
- The previous [Lummios API candidate](https://developers.lummios.com.br/docs.html) remains the explicit adjusted-price route pending a permitted key, entitlement and terms. BBAS3 2024 split, all ex-date distribution adjustments, PETR4 share class and actual index conventions require review. The newly discovered [PulseFlat catalog](https://pulsedatalabs.github.io/PulseFlat/) advertises adjusted Yahoo-sourced equities through October 2026, but underlying data rights, target tickers and price-field semantics were not verified. Do not infer an upstream data license from open-source pipeline code. No raw datasets acquired, no account created or purchased.
- A useful independent benchmark candidate emerged: [B3's October 3, 2024 announcement](https://www.b3.com.br/pt_br/noticias/indices-8AE490C89248D278019257648E1C3D93.htm) introduced IBEE (state-controlled) and IBEP (private-controlled) effective October 7, 2024. Both are derived from Ibovespa membership and use periodic rebalancing and ownership disclosures. [IBEE methodology page](https://www.b3.com.br/pt_br/market-data-e-indices/indices/indices-de-segmentos-e-setoriais/indice-bovespa-b3-estatais-ibov-b3-estatais.htm), [IBEP methodology page](https://www.b3.com.br/pt_br/market-data-e-indices/indices/indices-de-segmentos-e-setoriais/indice-bovespa-b3-empresas-privadas-ibov-b3-empresas-privadas.htm) describe total-return indices. They are potentially more efficient starting comparators for the institutional hypothesis than reconstructing an entire ownership panel. However the state index contains focal firms and has sector/weight concentration, not an independent corporate replication or a matched causal contrast. Use only a distinct future exploratory design with qualified post-launch observations (flag any pre-launch reconstructed series), sector/weight and ownership review, equivalent financial controls, and date-level dependence. Do not substitute these indices for frozen IBOV. No daily histories obtained or comparisons fitted.

The remaining blocking input is an authorized, adjusted BBAS3/PETR4 and true IBOV panel aligned to the 501 dates, with reviewed provenance, rights and corporate actions. Real market replay remains not evaluable; December prospective calendar and historical v1 unchanged. The practical next action is acquire those private series once, run the pinned replay, then decide whether the institutional index comparison deserves a separate study. Do not continue producing provider lists or additional theoretical layers solely to compensate for missing prices.
