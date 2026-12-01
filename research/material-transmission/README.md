# Material reproduction and issuer transmission inquiry

Status: **executed descriptive research**, as of 2026-12-01; no forecast, causal mediation, security-price test or astrological validation. Scope: 2019–2025 completed quarters; year-on-year comparisons 2020–2025, subject to genuine gaps. [Frozen protocol](PROTOCOL.md), [reconciliation amendment](RECONCILIATION-PROTOCOL.md), [income supplement](INCOME-ADDENDUM.md), [portable method](../../skills/astrofinancial-sensemaking/references/material-transmission.md).

## What was executed

Public BCB SGS, IBGE SIDRA and ANP distributor fuel data; CVM consolidated ITR/DFP archives for Banco do Brasil (CVM 1023) and Petrobras (CVM 9512). The [acquisition job](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46707879280) returned all 14 CVM archives, 84 months for each of five monthly SGS series, 1,760 observed USD/BRL days, 28 quarterly consumption observations and 6,804 state-month-product ANP observations (27 states × 84 months × 3 products). The daily Brent FRED request timed out; the official EIA monthly history supplied 84 transcribed observations as a disclosed fallback. Quarter average is an equal-month mean, not a daily average or an issuer realized price.

The [separate replay and income job](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46708799624) passed exact offline replay of 8 comparisons over 28 periods and retrieved 84 months each for two additional income series. Replay uses Node.js only for this research record, not the portable runtime.

| Retained input | Qualification |
|---|---|
| [BCB SGS](https://www.bcb.gov.br/estabilidadefinanceira/creditodata) | 20541 PF credit stock, 20633 monthly PF credit origination, 21084 delinquency share, 29037 debt/income, 29034 seasonally adjusted debt-service/income, 1 daily USD selling rate. Stocks/ratios at quarter end; flow summed; FX mean of available days. |
| [IBGE SIDRA 5932](https://sidra.ibge.gov.br/tabela/5932) | Variable 6561, category 93404, household consumption real YoY growth; not a nominal expenditure level. |
| [ANP open fuel data](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos) | Distributor sales, m³. Gasoline C + hydrated ethanol is a volumetric sum, not energy equivalence, Petrobras sales or household-only fuel. Diesel includes business/agriculture/freight demand. |
| [CVM DFP](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp) and [ITR](https://dados.cvm.gov.br/dataset/cia_aberta-doc-itr) | Exact issuer, consolidated scope, current period, latest version in each reporting reference, preserved account codes, captions, scale and intervals. |
| [EIA Europe Brent spot monthly](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=M&n=PET&s=RBRTE) | Release 2026-11-25; selected source-table transcription, not a downloaded daily file. |
| [Income context](income-context.json) | SGS 29029 and 29030 nominal disposable income (broad/restricted), rolling 12-month totals at quarter end. |

The selected records, URLs, hashes and retained analysis are in [macro-input.json](macro-input.json), [issuer-input-2019-2021.json](issuer-input-2019-2021.json), [issuer-input-2022-2025.json](issuer-input-2022-2025.json), [brent-monthly-eia.json](brent-monthly-eia.json), [aggregate-result.json](aggregate-result.json) and [income-context.json](income-context.json). Original archives not redistributed. See [data notices](DATA-LICENSE.md). Run `node research/material-transmission/replay.mjs` from checkout for exact comparison of the core retained result; income context is a separately acquired supplement. The retained values reflect revised historical sources, not an as-known trading panel.

## Coverage and financial identity

Petrobras has 28 quarter observations for all four selected DRE measures. BB has 16 (2022–2025) for five selected DRE measures, and 18 balance-sheet credit observations (including 2020/2021 year end). Selected consolidated ITR accounts unavailable for BB 2019–2021: no imputation, annual-to-quarter allocation or zero. Annual top-line and gross result exist throughout 2019–2025. For 2019 annual bank net/credit/provision, selected accounts are absent. Full-year figures come directly from DFP, not a sum of quarterly rows.

Bank DRE 3.01 is financial intermediation revenue, 3.03 gross intermediation result; 3.04.01 expected credit provision expense is signed. BPA 1.02.04.04 is a reported credit-operations account, not an individual credit portfolio. Petrobras DRE 3.01 is sales/service revenue and 3.03 gross result. Consolidated profit 3.11 differs from attributable profit 3.11.01 and from adjusted managerial profit. Q4 flow is annual less September YTD where available; direct-quarter sums are separately checked. In 2019 Petrobras Q1–Q3 direct-quarter revenue sum exceeded September YTD by BRL 9,143m, gross result by 1,591m. The Q4 residuals differ by those amounts; do not assert the four retained direct/residual quarters add to the annual result. This is a mixed-vintage discrepancy, not necessarily an error by the issuer. All exact discrepancies and derivations are retained.

## Descriptive results

Year-on-year percent changes for positive stock/flow series; delinquency is percentage-point change and BB gross result is signed BRL million change. Real consumption growth is published directly. Pearson correlations and same-sign counts describe paired observations; no significance test or predictive inference from these small, serially dependent, overlapping-year samples. Exclusions are sensitivity views, not independent tests. The six main comparisons and two distinct context links are all shown.

| Comparison | n | r | Same sign | Excl. 2025 r (n) | Excl. 2020Q2 & 2021Q2 r (n) |
|---|---:|---:|---:|---:|---:|
| Real household consumption / PF origination | 24 | 0.662 | 19/24 | 0.660 (20) | 0.386 (22) |
| Real consumption / gasoline C + hydrated ethanol | 24 | 0.932 | 21/24 | 0.941 (20) | 0.829 (22) |
| Real consumption / diesel | 24 | 0.590 | 21/24 | 0.603 (20) | -0.149 (22) |
| PF origination / BB intermediation revenue | 12 | -0.266 | 7/12 | -0.278 (8) | -0.266 (12) |
| PF delinquency (pp) / BB gross intermediation (BRL change) | 12 | -0.404 | 4/12 | 0.427 (8) | -0.404 (12) |
| Road fuel / Petrobras revenue | 24 | 0.264 | 13/24 | 0.270 (20) | -0.250 (22) |
| Brent / Petrobras revenue (context) | 24 | 0.962 | 20/24 | 0.966 (20) | 0.942 (22) |
| USD/BRL / Petrobras revenue (context) | 24 | -0.342 | 11/24 | -0.375 (20) | -0.244 (22) |

The consumption/fuel association remains strong outside the two pandemic/reopening quarters. Diesel and fuel/Petrobras associations are sensitive to those two periods. Brent co-moves strongly with Petrobras revenue even after the exclusion, but price, exchange, volumes, export mix, and margins all remain distinct; pairwise correlations cannot attribute marginal contributions. FX is also correlated with oil cycles and other shocks; its negative pairwise sign is not a ceteris-paribus currency effect.

Bank quarterly links are short and regime-sensitive. Delinquency/gross-result correlation reverses from -0.404 to +0.427 when 2025 is excluded. Annual views (six pairs, not independent) are +0.655 for PF origination/BB revenue; -0.777 for delinquency/gross result; +0.089 for road fuel/Petrobras revenue. Annual aggregation and coverage change the sample and estimand. There is no universal signed consumer-demand-to-company relation.

### Contrasting observed periods

| Period | Real consumption YoY | PF origination YoY | Road-fuel YoY | Brent YoY | Petrobras revenue YoY |
|---|---:|---:|---:|---:|---:|
| 2020Q2 | -11.2% | -11.32% | -23.02% | -57.43% | -29.86% |
| 2021Q2 | +9.7% | +45.26% | +17.50% | +134.58% | +117.51% |
| 2022Q2 | +5.5% | +24.56% | +4.43% | +64.95% | +54.42% |
| 2025Q4 | +1.0% | +11.27% | +3.75% | -14.72% | +5.03% |

These are period contrasts, not precisely timed news events or identified causal effects. During 2020Q2, PF outstanding rose 8.45% despite fewer originations; outstanding and new credit are different quantities. In 2022Q2 BB financial revenue was BRL 57.47bn; the 2021 comparable quarter is missing. In 2025Q4 BB financial revenue rose 19.16% and gross intermediation increased BRL 0.597bn, while PF delinquency rose 1.49 pp. The bank's signed provision expense fell BRL 0.801bn (became more negative).

## 2025 observed financial bridge

| Metric | 2024 | 2025 |
|---|---:|---:|
| PF credit outstanding (BRL trillion, Dec) | 3.965 | 4.436 |
| PF credit origination (BRL trillion, full year) | 3.982 | 4.342 |
| PF delinquency (Dec) | 3.63% | 5.12% |
| Debt/income (Dec) | 48.45% | 49.70% |
| Debt-service/income (Dec) | 26.80% | 28.09% |
| Broad nominal disposable income (BRL trillion, trailing year) | 8.383 | 9.181 |
| Restricted nominal disposable income (same units/horizon) | 6.430 | 7.080 |
| Gasoline C + hydrated ethanol sales (million m³) | 66.14 | 67.89 |
| Brent monthly-mean average (USD/barrel) | 80.53 | 69.10 |
| BB consolidated financial intermediation revenue (BRL bn) | 273.505 | 319.462 |
| BB gross intermediation result (BRL bn) | 104.514 | 101.011 |
| BB signed expected credit provision expense (BRL bn) | -47.706 | -66.633 |
| BB attributable result (BRL bn) | 26.359 | 13.698 |
| Petrobras consolidated revenue (BRL bn) | 490.829 | 497.549 |
| Petrobras gross result (BRL bn) | 246.462 | 236.998 |
| Petrobras attributable result (BRL bn) | 36.606 | 110.129 |

Nominal income grew 9.52% (broad) and 10.11% (restricted); no deflated or per-household purchasing power inference. Debt-service and delinquency rose despite nominal income growth. Credit revenue does not imply net profit; risk expenses, funding, mix and institutional provisions intervene. BB's [4Q25 managerial release](https://api.mziq.com/mzfilemanager/v2/d/5760dff3-15e1-4962-9e81-322a0b3d0bbd/4da42c05-f2c5-c078-01a2-581b98dce294?origin=2) reports adjusted 2025 net income BRL 20.7bn (-45.4%), individual credit portfolio BRL 357bn (+7.6%), overall delinquency 5.17%, individual 6.56%, agro 6.09%. Management describes agribusiness deterioration and changes under CMN Resolution 4,966/2021 effective January 2025. Those managerial/Brazilian regulatory measures do not reconcile mechanically to consolidated IFRS selected accounts; do not transfer the rule change automatically to every accounting line. National PF delinquency is not BB-specific.

Petrobras [2025 results announcement](https://agencia.petrobras.com.br/w/lucro-l%C3%ADquido-da-petrobras-alcan%C3%A7a-r-110-bilh%C3%B5es-em-2025) reports BRL 110.1bn attributable profit, 11% higher oil and gas production, Brent decline and FX effects. Domestic demand, production, exports, price policy, costs and non-operating impacts must be traced separately. Gasoline grew 5.06%, hydrated ethanol declined 2.30%, diesel grew 3.05% in 2025. Brazil's E30/B15 blending change effective August 1, 2025 is a composition/mandate rival; volume sum does not measure fossil content or energy demand. No claim that domestic consumers caused either issuer's profit outcome.

## Independent hypothesis construction (E0; not tested)

**Western tropical branch.** Traditional fixed modality suggests a persistence/continuation question, not a bullish or bearish sign. Future candidate: predeclare a specific fixed-sign Moon exposure and matched non-fixed exposure from calculated tropical longitude, measured before a repeated human-intermediate observation. Compare continuation of an already measured expectation or action propensity, versus an ordinary calendar/carryover model; rival is greater rigidity followed by delayed revision or no incremental effect. Do not classify quarterly averages by one chosen day's sky. Distinguish role, affordability, prices and opportunity before an issuer outcome. Use the [contextual method](../../skills/astrofinancial-sensemaking/references/contextual-hypotheses.md) to choose exposure support and register one primary horizon on a separate eligible panel.

**Vedic sidereal branch.** Independently consider lunar Tithi (Sun–Moon elongation; explicit instantaneous convention versus sunrise Panchanga) as a symbolic cadence candidate for initiation versus persistence of an independently measured action. Alternatively consider the traditional Saturn role in obligation/delay using a prespecified Parashari directed relationship, declared ayanamsa and actual calculated geometry; do not equate this to Western fixed modality. Choose one distinct primary exposure and one temporal observation rule before collecting evaluation outcomes; test delayed realization versus no effect, with elapsed time, calendar, income, credit terms and prior intention as rivals. No inferred Dasha/Lagna, participant profile or automatic financial direction. Shared astronomical inputs do not make two traditions independent empirical replications.

**Integration.** These are proposed questions, not demonstrated psychological or astrological mechanisms. The current aggregate panel cannot observe individual temporal response, beliefs, natal differentiation, financial choices or the proposed mediator. Neither branch was calculated or fitted to this panel. Use only permissioned future observations and frozen baselines; disclose if required data remain unavailable. Preserve earlier negative trials, including fixed-axis and behavioral-transmission results.

## Next useful inquiry

Qualify adjusted equity inputs and publication clocks for BBAS3, ITUB4, PETR4 and PRIO3; examine sector versus issuer-specific exposure, ownership and policy using actual matched observations. Separate business performance from shareholder returns, news from effective dates and valuation. First reconcile the already frozen prospective calendar against the specified observations, without refitting. Only then register and execute a new prospective or untouched sector-conditioned comparison if data and independent exposure support permit. No automatic trade recommendation.
