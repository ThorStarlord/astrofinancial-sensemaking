# Human-Mediated Astrofinancial Sensemaking

## Research decision

Prioritize the embodied human subject when the question concerns subjective experience, cognition, affect, motivation or collective behavioral dynamics. An organization has socially constituted agency, authority and material/institutional constraints; it is not an organism with an individual psyche. Human mediation is a hypothesis, not an established astrological influence or an ontology that invalidates every other tradition.

The [portable human-mediated method](../../skills/astrofinancial-sensemaking/references/human-mediated.md) retains conventional economic, human-mediated, entity-centered, symbolic-event and belief-mediated rivals; provides independent Western and Vedic interpretive boundaries; defines observable actor populations; and separates aggregate expectations, actual actions, latent psychology and market outcomes. The [case reconciliation](CASE-RECONCILIATION.md) applies this distinction to three existing BBAS3/PETR4 decision episodes without presenting them as new observations. No personal data, inferred mental states, or human participants.

## Executed aggregate-expectations inquiry

The [protocol](PROTOCOL.md) was frozen at commit [c829f9f7](https://github.com/ThorStarlord/astrofinancial-sensemaking/commit/c829f9f74cacc8b0651b7e8b37acdca31f120977) before outcomes were retrieved. It concerns a public aggregate intermediate (reported professional forecasts), not investor sentiment in general, individual psychological measurements, corporate natal charts or financial mediation. The [actual successful workflow](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46549063448) ran source commit 44955dd243b8f97730e946ff6f7e650ed6f331f3, job 142307371222. [Aggregate receipt](aggregate-result.json) retains exact source URLs, response digests, counts, observed metadata, runner/protocol digests, thresholds and all results.

Acquisition correction: runs [46548697546](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46548697546), [46548859188](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46548859188) and [46548940327](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46548940327) stopped at HTTP 400 in the first Focus request before fitting any outcomes. The diagnostic described incompatible Edm.Boolean/Edm.String types. A Boolean-selection trial also failed. The successful runner verified live OData metadata (Suavizada and Data both Edm.String; baseCalculo Edm.Int32), used explicit parentheses and percent-encoded spaces in the filter, and retained the original IPCA/S/0 selection. The precise parser failure mechanism is not independently isolated; no analysis endpoints, thresholds, date splits or exposure definitions changed.

- 1,760 actual Focus reference dates, 2019-01-02 through 2025-12-31, each matched exactly to a BCB FX reference date; zero extra or missing dates relative to that series.
- Seven Focus HTTP 200 responses and four official BCB macro HTTP 200 responses. Macro rows: 2,192 + 1,826 Selic and 1,504 + 1,256 PTAX; maximum calendar-day lag for the three controls 1, 1, 5. Largest observed survey gap five days.
- Swiss Ephemeris 2.10.03 Moshier, NumPy 2.3.5; 15:00 UTC date-reference geometry, not actual forecast submission or publication time. 980 training targets through 2022-12-23, five purged targets, 754 later targets from 2023-01-02 through 2025-12-31.
- Two aggregate outcomes (absolute median revision and absolute dispersion change in percentage points), separate tropical/Lahiri fixed-sign flags, identical baseline containing aggregate history, calendar, lagged macro context and generic lunar timing, training-only ridge fit. Exactly four comparisons; no tuning after viewing results.

| Outcome | Frame | Baseline MSE | Augmented MSE | Relative reduction | Later fixed / other |
|---|---|---:|---:|---:|---:|
| Absolute median revision | Tropical | 0.000522034906 | 0.000522619475 | -0.111979% | 246 / 508 |
| Absolute median revision | Lahiri | 0.000522034906 | 0.000520201970 | +0.351114% | 248 / 506 |
| Absolute dispersion change | Tropical | 0.000059011064 | 0.000059293527 | -0.478661% | 246 / 508 |
| Absolute dispersion change | Lahiri | 0.000059011064 | 0.000058965443 | +0.077310% | 248 / 506 |

All four failed the 5% practical improvement and positive interval lower-bound screen; all eight paired circular-block bootstrap intervals (98.75%, 20/60 observations) include zero. Even the raw median-revision contrasts differ in direction across zodiac conventions: tropical fixed 0.014572 vs other 0.015092 pp, Lahiri fixed 0.016208 vs other 0.014292 pp. These are descriptive comparisons, not independent confirmations or evidence of opposing psychological processes.

**Disposition:** no demonstrated useful incremental fixed-sign information for this particular aggregate intermediate. Do not refit this spent later partition, select a different proxy because it produces a better result, or assert a general null about all astrology. A rolling professional forecast aggregate reflects information, horizon mechanics, respondent composition and institutional forecasting practices; it does not directly measure individual subjectivity. Exact release vintages, macro announcement surprises and independent prospective data remain unqualified. No causal identification, trading-behavior panel, financial target or individual/collective mental-state measurements. The negative result is exploratory E2, not proof of absence or an independently replicated null.

## Reproduction and rights

From repository root with Python 3.11, permitted optional Swiss Ephemeris (pyswisseph==2.10.3.2), numpy==2.3.5, exchange-calendars==4.13.1 and network access to official BCB public endpoints:

```sh
PYTHONPATH=skills/astrofinancial-sensemaking/scripts python research/human-mediated/study.py
```

Data source: [BCB Market Expectations](https://www.bcb.gov.br/controleinflacao/expectativasmercado), [public Focus dataset (ODbL)](https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado), BCB SGS 432/1. Only aggregate result and source fingerprints retained; no raw response records, personal information, or proprietary market/ephemeris data redistributed. Historical public records may be revised; re-acquisition must compare response hashes and disclose any differences.

## Next development choice

Do not immediately add more fixed-sign proxies. Advance **Human-Mediated Financial Transmission** through documented, observable decisions and independently qualified aggregate behavior: distinguish forecast revisions from actual portfolio/flow decisions, and trace rate/credit vs oil/distribution mechanisms. A separate empirical design can examine expectation-to-behavior and behavior-to-market links if timestamped permissioned data exist, with lagged economic/news controls, independent outcomes, temporal ordering and rival models. Individual natal-response research and randomized belief/framing research are separate voluntary, ethics-conscious study designs; they require consent, valid measurements, privacy safeguards, and independent exposure periods. No recruitment, new financial model or causal mediation study executed here. Existing corporate charts and frozen studies are preserved.
