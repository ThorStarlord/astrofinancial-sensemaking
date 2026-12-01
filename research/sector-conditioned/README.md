# Comparative sector-conditioned research

Status: executed conventional issuer and historical price comparisons; executed outcome-blind astronomical feasibility; **not** a qualified total-return, causal ownership, human-mediated, or astrofinancial validation. As of 2026-12-01. [Protocol](PROTOCOL.md), [reconciliation](RECONCILIATION.md), [prospective design](PROSPECTIVE-DESIGN.md). Resume v0.5.10 at 53ebc23e74a74c726ed46a0ef8862aab95213823 ([canonical validation](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46709324026)). Reuse the [material transmission inquiry](../material-transmission/README.md), prior [BovDB qualification](../equity-provider-qualification/README.md), [equity input recovery](../equity-input-recovery/README.md) and frozen calendars without rewriting or fitting their reserved outcomes.

## 1. The four securities, and why the pairs are imperfect

| Pair | Sector mechanisms | Institutional differentiation and rivals |
|---|---|---|
| BBAS3 / ITUB4 | Borrower mix, loan growth, financial margin, funding, credit loss, capital and regulatory rules | BB common shares, federal control ([BB ownership](https://ri.bb.com.br/en/faq/ownership/)); ITUB preferred shares, privately controlled by IUPAR (51.71% of common shares at 2025 year-end, [2025 Form 20-F](https://www.sec.gov/Archives/edgar/data/1132597/000113259726000132/itub-20251231.htm)). Different size, portfolios, provisions, accounting and share rights. |
| PETR4 / PRIO3 | Crude realization, production, acquisition, cost, royalties, debt, FX and taxes | PETR preferred shares; federal voting control (50.26% of ordinary shares in October 2026, [Petrobras shareholding](https://www.investidorpetrobras.com.br/en/overview/shareholding-structure/)); PRIO common shares and independent upstream-focused producer ([PRIO ownership](https://ri.prio3.com.br/en/corporate-governance/corporate-governance/)). Domestic refining/price policy versus upstream field acquisition and production mix. |

Current governance references are descriptive as-of evidence, not proven time-varying control measurements for 2022–23. See earlier source-qualified [issuer catalog](../comparative-resonance/qualified-catalog.json) for exact CNPJ/CVM identities. Differences do not identify a state-control coefficient: share class, size, liquidity, sector subsegments, borrower/asset exposure, operating and funding models confound. No claim about individual psychology.

## 2. Actual historical price research (2022–23)

Source: [BovDB v3](https://github.com/Ginfofinance/BovDbV3repository), CC BY-NC 4.0 as published by authors; noncommercial research only. Cite Cardoso, F. et al. (2021), *BovDB: The data set of stock quotes for machine learning on all companies from B3 between 1995 and 2020*, Brazilian Symposium on Databases, Dataset Showcase. Underlying third-party rights not independently certified. No raw prices, factors, event rows, or daily return rows retained or redistributed. Read-only archive retrieved/extracted transiently (262,721,009 bytes; SHA-256 d9472a983a5f6193e6e32687f3910a5e5f5ce38e298df88c299bfb370fc56924, matches prior inspection). [Actual source/analysis run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46712271734), job 142874683664, revision e566b3c7920a5b7c97dd4565aff436ec5431b2be. [Aggregate result](price-result.json) and [runner](price_study.py). No automated B3 public hub scraping or authentication bypass.

All four series have 498/498 BVMF library candidate closes, exact dates, no duplicates or invalid selected price/factor observations. Event ledger and factor changes are distinct; known event dates / adjacent factor changes: BBAS3 16/15, ITUB4 32/17, PETR4 8/8, PRIO3 1/0. **Zero exact overlaps** between event dates and factor changes per ticker; do not infer full cash adjustment or shift factors ad hoc. Screen all four jointly: 173 excluded sessions around listed events/factor movements, 214 removed adjacent return pairs; 283/497 (56.94%) retained, 144 in 2022 and 139 in 2023. These are raw adjacent log close changes on constant-factor, known-event-screened observations, not certified total-return changes. Unrecorded events and selection remain possible. Return means are not wealth growth or a strategy; no gap bridging.

| Pair | Full r | 2022 r | 2023 r | Same sign | SD of daily log spread |
|---|---:|---:|---:|---:|---:|
| BBAS3-ITUB4 | 0.621 | 0.667 | 0.553 | 207/283 | 1.51% |
| BBAS3-PETR4 | 0.481 | 0.608 | 0.270 | 178/283 | 2.04% |
| BBAS3-PRIO3 | 0.239 | 0.267 | 0.186 | 168/283 | 2.72% |
| ITUB4-PETR4 | 0.347 | 0.456 | 0.191 | 170/283 | 2.21% |
| ITUB4-PRIO3 | 0.244 | 0.305 | 0.149 | 159/283 | 2.65% |
| PETR4-PRIO3 | 0.420 | 0.457 | 0.360 | 183/283 | 2.53% |

BBAS3–ITUB4 moves together more strongly than PETR4–PRIO3 in this sample. The cross-sector federally controlled pair also co-moves (r=.481), but the two controlled-minus-private spreads correlate only .148 overall, .234 in 2022 and .033 in 2023. Common drivers, including market and omitted exposures, may account for the pattern; neither weak nor strong spread correlation isolates government-control effects.

### Contemporaneous peer and index explanatory baselines

Train intercept/slope on 144 2022 observations, evaluate 139 2023 observations (chronological comparison, not an untouched confirmatory validation). Same-day realized peer or Ibovespa log change is an explanatory variable, **not an available ex ante predictor**. Ipeadata source [GM366_IBVSP366](https://www.ipeadata.gov.br/), metadata and response hashes retained. The server returned outside-range rows despite the filter (7,844), plus nine in-range non-session dates. No outside-range observations were used: exactly matched endpoints, no interpolation; all 283 retained price pairs had index values. Updated local filter is a source receipt improvement; original result is from the recorded run, not a new price rerun.

| Target | Peer evaluation MSE | Index evaluation MSE | Train-mean comparator MSE | Peer reduction | Index reduction |
|---|---:|---:|---:|---:|---:|
| BBAS3 | 0.000173375 | 0.000172769 | 0.000233225 | 25.66% | 25.92% |
| PETR4 | 0.000327275 | 0.000332049 | 0.000374552 | 12.62% | 11.35% |

Both baseline relationships retain substantial unexplained variance; no test of causal contribution or prediction. Index includes large securities, so shared constituent exposure and simultaneous determination are expected. No claim that peer residual isolates ownership, sentiment or celestial exposure. Keep event-screened price study separate from original frozen 501-session v1 and its centered-peak / total-return requirements. The original provider has incomplete 2024–25 coverage; Lummios BBAS3 needs authorized credentials and PETR4 adjustment timing unresolved. Do not relabel the current sample as qualified adjusted history.

## 3. Official comparable accounting observations

[Actual CVM acquisition run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46712271734), job 142874683304; 8 DFP/ITR archives (2022–25), 64 issuer-quarter observations, 64 filing references, 67 observed versions. [Retained results](issuer-result.json), [inputs by year](issuer-input-2022.json), [2023](issuer-input-2023.json), [2024](issuer-input-2024.json), [2025](issuer-input-2025.json). Exact source hashes/URLs, CNPJ/CVM selection, consolidation, caption, period, currency and filing version; [CVM ITR](https://dados.cvm.gov.br/dataset/cia_aberta-doc-itr) and [DFP](https://dados.cvm.gov.br/dataset/cia_aberta-doc-dfp). Data extracts/derived database ODbL 1.0, attribution to CVM; [notices](DATA-NOTICES.md). Prior 96 matching BB/PETR quarterly values exactly reconciled. [Independent replay job](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46712737139) passes exact calculation from retained inputs.

DRE 3.01 and 3.03 captions differ across banks vs oil. ITUB net attributable 3.09.01 vs 3.11.01 for other issuers; code alone insufficient; actual labels guarded. Reported bank financial intermediation revenue is not net interest income, managerial total operating revenue, or sales. Q4 annual less September YTD, not an invented quarter. Direct-quarter sums differ from September cumulative: ITUB 2022 revenue BRL30,373m and gross BRL6,604m; PRIO 2023 revenue and gross each BRL261.808m. Causes not established; mixed vintages/accounting scopes. Retain alternate residuals and omit affected current/prior Q4 pairs in sensitivity. Do not treat these quarter flows as an exact same-vintage identity.

Full-year direct DFP comparison, BRL billion (growth in percent):

| Ticker | Revenue 2024 | Revenue 2025 | Growth | Attributable 2024 | Attributable 2025 | Growth |
|---|---:|---:|---:|---:|---:|---:|
| BBAS3 | 273.505 | 319.462 | 16.80% | 26.359 | 13.698 | -48.03% |
| ITUB4 | 335.328 | 387.118 | 15.44% | 41.085 | 44.857 | 9.18% |
| PETR4 | 490.829 | 497.549 | 1.37% | 36.606 | 110.129 | 200.85% |
| PRIO3 | 14.361 | 15.584 | 8.52% | 10.302 | 2.251 | -78.14% |

BB's 2025 expected credit provision expense increases in magnitude from BRL47.706bn to 66.633bn; the earlier [material inquiry](../material-transmission/README.md) retains its credit/agro risk and accounting transition context. Itaú's consolidated attributable profit growth 9.18% differs from the source-reported recurring managerial result (BRL46.83bn, +13.1%); [20-F](https://www.sec.gov/Archives/edgar/data/1132597/000113259726000132/itub-20251231.htm) gives accounting basis and risks. For PRIO, its [March 10 2026 earnings release (issuer document mirror)](https://financialfilings.com/filings/prio-sa/earnings-release/2026/60064522/) describes greater production/sales and Peregrino acquisition, higher depreciation and financing expenses, and the [Portuguese release](https://financialfilings.com/filings/prio-sa/earnings-release/2026/60064532/) identifies exceptional tax-credit recognition in 4Q24 as a large base effect. USD management/ex-IFRS16 figures are not the BRL DFP values. Petrobras's commodity prices, output, domestic pricing and non-operating effects are separately documented in the material inquiry. This is a same-sector contrast, not the isolated effect of government control.

| Pair | Quarterly measure | n | r | Same sign | Sensitivity n | r excluding affected vintage pairs |
|---|---|---:|---:|---:|---:|---:|
| BBAS3-ITUB4 | revenue_yoy | 12 | 0.279 | 10/12 | 11 | 0.085 |
| BBAS3-ITUB4 | gross_yoy | 12 | -0.164 | 9/12 | 11 | -0.145 |
| BBAS3-ITUB4 | attributable_yoy_difference | 12 | 0.030 | 6/12 | 12 | 0.030 |
| PETR4-PRIO3 | revenue_yoy | 12 | -0.195 | 6/12 | 10 | -0.094 |
| PETR4-PRIO3 | gross_yoy | 12 | -0.025 | 5/12 | 10 | -0.241 |
| PETR4-PRIO3 | attributable_yoy_difference | 12 | -0.757 | 2/12 | 12 | -0.757 |

All 2023–25 matched YoY quarters; growth only positive amounts, attributable profit signed BRL-million changes. Supplemental [sensitivity](vintage-sensitivity.json) drops any comparison with affected Q4 in current or lagged year; not independent evidence. In particular, the bank revenue correlation falls .279 to .085 after dropping 2023Q4. Petroleum attributable-result changes have negative co-movement (-.757), which remains descriptive with just 12 overlapping observations, scale, tax and other confounders. No significance claims.

### Filing delivery clocks

| Ticker | References | Min days | Median days | Max days | Latest version >1 |
|---|---:|---:|---:|---:|---:|
| BBAS3 | 16 | 38 | 41.5 | 50 | 0 |
| ITUB4 | 16 | 35 | 37.5 | 43 | 1 |
| PETR4 | 16 | 28 | 39.5 | 85 | 2 |
| PRIO3 | 16 | 31 | 36 | 72 | 0 |

Days from period end to selected-version CVM receipt, not event-time or verified earliest public disclosure. E.g., Petrobras 2023 DFP version 1 received 2024-03-08, v2 2024-03-25; Itaú 2025 DFP v1 2026-02-04, v2 2026-02-12; Petrobras 2025Q2 v1/v2 both 2025-08-07 (intraday order unknown). Never backdate latest values to reference period or use receipt date as a known release timestamp; a point-in-time dataset needs original versions and actual release times. No event-return regression using these revised values.

## 4. Prospective reconciliation and distinct astronomical questions

As-of 2026-12-01 before B3 regular close, none of the full specified outcome windows in [integrated prospective observations](../integrated-realization/prospective-observations.md) or the [frozen December calendar](../fixed-axis-resonance-v2/README.md) have elapsed. Dec 1 starts contact runs; no complete daily/future-five-session peak label. Dec 8/22 ex dates, December/January/February observation windows and payment dates remain pending under their original contracts. Distinguish future observation not yet possible from available-but-unqualified market inputs. No original frozen file changed. No backdating or substitution of 2022–23 data for future windows.

New independent E0 candidates at fixed 12:00 UTC (not a verified venue open/close): Western tropical fixed Moon symbolic persistence/rigidity; Vedic Lahiri Saturn directed full-sign drishti to Moon (offsets 2/6/9), symbolic obligation/restraint/delay. Tithi recorded as deterministic phase context, not an independent second exposure over full phase. Selection made before computing dates; no financial outcomes accessed in this geometry inquiry. [Failed calendar-bound run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46712585955) stopped before any geometry; explicitly constructing the full candidate calendar solved the issue without changing scope. [Successful run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46712737139), job 142876372376; Swiss 2.10.03 Moshier geocentric apparent ecliptic of date, Lahiri and flags checked, BVMF 4.13.1. [Retained 2027 candidate geometry](sky-support-result.json), [script](sky_support.py).

| Cell | Candidate sessions |
|---|---:|
| Neither | 125 |
| Western only | 66 |
| Vedic only | 47 |
| Both | 11 |

Western 77 dates in 46 contiguous session runs; Vedic 58 dates in 35 runs; maximum run 3 each. Joint cell occurs June–September only, so overlap is sparse and confounded with season/regime. 498 independent flag reclassifications from stored rounded longitudes agreed. These are dates/runs not independent actors, statistical power or realized market sessions. Do not fit an interaction solely because both exposures exist. Separate hypotheses do not constitute independent empirical replication; same sky is shared.

The future financial candidate compares within-sector absolute spread of independently qualified total returns and possible relative continuation/delayed adjustment with pre-available ordinary controls. The full outcome contract, estimator and fresh comparison support still need qualification before any reserved outcomes. Human mediation would require independently observed subject/state/action and temporal alignment, not a market proxy alone. No astrology fit, no predictive claim, no new required runtime. Existing prior negative FX/index studies preserved.

## 5. Continuation

Complete adjusted-price and action-ledger qualification on permitted data; reconcile the December frozen study only after five actual January context sessions exist, and the integrated observation windows as they mature. Advance independent research that does not depend on this block: dated issuer disclosure and policy-event reconstruction with within-sector contrasts and actual release/effective/session clocks, ordinary market/sector exposures and rival mechanisms. A complete time-qualified publication panel is the next material prerequisite; never substitute latest DFP for point-in-time data or common-sky correlation for issuer or human mediation. No automated trading.
