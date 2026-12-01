# Risk bearing and observed Treasury allocation

Status: executed four-source cash-flow study, 62/63 complete event windows, same-security quantity/price decomposition. No participant linkage, shock identification, investor psychology, or astrofinancial validation. As of 2026-12-01; resume v0.5.14 b918fa16d89d76320387894c99bdc088539564ec ([canonical validation](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46767892620)). Reuse [market repricing](../market-repricing/README.md) and [expectation revision](../expectation-revision/README.md), no change to previous research or frozen prospective records.

## Source identity, execution, limits

[Protocol](PROTOCOL.md) frozen at 7032a4a9e44bba7db2ec7fa3a5f060bac7610b0c; first two fail-closed runs and source-driven [amendment](SOURCE-AMENDMENT.md) preserved (actual sales settlement header, new Reserva family); final successful [run 46771861521](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46771861521), job 143087173499, source dae74537b659ee08408b1fe3cc485544bf53b9b2. [Source receipt](source-receipt.json), [monthly records](monthly.json), [periods](periods.json), [63 event records](event-rows.json), [summaries](summary.json); independent JavaScript replay 8063 checks of arithmetic/aggregation/identity from retained records, not independent source authentication.

Official [sales](https://www.tesourotransparente.gov.br/ckan/dataset/vendas-do-tesouro-direto) and [redemptions](https://www.tesourotransparente.gov.br/ckan/dataset/resgates-do-tesouro-direto) ODbL. [Sales dictionary](https://www.tesourotransparente.gov.br/ckan/dataset/f0468ecc-ae97-4287-89c2-6d8139fb4343/resource/ab22ec7d-7ff9-4979-a3ed-fb234caae1f2/download/vendasdotesourodireto-metadados.pdf) and [redemptions dictionary](https://www.tesourotransparente.gov.br/ckan/dataset/f30db6e4-6123-416c-b094-be8dfc823601/resource/445e38cf-b3b3-4e08-879a-2724febcd861/download/resgatesdotesourodireto-metadados.pdf) distinguish cash basis and publication generally two business days later; source vintage may be revised. Actual date fields Data de Liquidacao da Venda (settled issuance), Data Resgate (settled early redemption, maturity, coupon). No verified investor order clock, participant count, transaction IDs, release timestamps, or private records. Early file has no PU; V/Q effective average only, not published execution-level price. No raw source panel or individual operations file retained.

| Dataset | Full rows | 2019–Nov26 selected | Distinct selected keys | Latest reference |
|---|---:|---:|---:|---|
| coupon | 443 | 245 | 245 | 2026-11-16 |
| early | 104232 | 73404 | 73404 | 2026-11-27 |
| maturity | 102 | 34 | 34 | 2026-11-16 |
| sales | 102433 | 42800 | 42789 | 2026-11-27 |

Four active CSV files inspected (207,210 full rows, 116,483 selected). No negative amounts, unknown families, nonpositive/missing voluntary quantity/value, or reported PU residual exceeding specified truncation bound; 11 extra sales records at repeated date/type/maturity keys retained by summation, not silently deduplicated or interpreted as unique transactions. Coupon and maturity sources are sparse payment ledgers, not daily continuous series. Early repurchases lack reported PU. Sales median abs reported V−PU×Q R$0.009629, max R$98.6943; retain reported V rather than reconstruct cash. 1,970 candidate sessions, 1,965 sale days, 1,961 early days; four missing sales dates Sep25, Oct2, Oct16, Oct23 2024 plus Nov30 2026; early missing first candidate session in each year and Nov30 2026. No extra days. Do not assume missing whole-program dates are no trades. Monthly totals are reported amounts, not imputed completeness; four 2024 sales omissions need independent reconciliation. Annual/Jan–Oct sums use all reported dates through Oct31 2026; sales/early have current source max Nov27. Contractual ledgers report last Nov16; no exhaustive payout accounting claimed. Treasury Educa+ has 11 maturity-file records (selected), meaning classification alone does not demonstrate conventional single final maturity for payout issues; preserve as source-reported maturity-category amounts. No assumption that all Renda+/Educa+ installments are captured by three redemption datasets.

## Actual cash allocation

Nominal BRL billions, annual 2019–25 and comparable Jan–Oct:

| Period | Sales | Early | Sales−early | Maturity | Coupon | Recorded net cash |
|---|---:|---:|---:|---:|---:|---:|
| 2019 | 30.883 | 21.325 | 9.558 | 9.026 | 0.566 | -0.033 |
| 2020 | 24.615 | 24.259 | 0.356 | 1.812 | 0.633 | -2.089 |
| 2021 | 32.583 | 19.493 | 13.090 | 3.399 | 0.651 | 9.040 |
| 2022 | 42.418 | 24.380 | 18.037 | 0.791 | 0.818 | 16.428 |
| 2023 | 46.625 | 28.916 | 17.708 | 5.815 | 0.959 | 10.934 |
| 2024 | 67.878 | 36.910 | 30.968 | 15.358 | 1.125 | 14.484 |
| 2025 | 89.283 | 37.500 | 51.782 | 13.678 | 1.413 | 36.691 |
| 2025_jan_oct | 73.613 | 30.916 | 42.697 | 13.678 | 1.104 | 27.915 |
| 2026_jan_oct | 114.599 | 42.441 | 72.158 | 23.200 | 1.461 | 47.497 |

Sales from issuer viewpoint are investor purchases. Early redemption is not maturity or coupon; net voluntary cash excludes contractual payments. Recorded net cash subtracts all three reported payment categories; not a stock, profit, return, total wealth, investor-level flow or complete sovereign funding measure. No inflation adjustment. 2026 Jan–Oct nominal sales +55.68%, early +37.28%. Preserve denominator and actual amounts. Relative sale shares are compositional (sum one), not same-investor switching.

| Family | Jan–Oct 2025 sales share | Jan–Oct 2026 sales share | 2025 BRL bn | 2026 BRL bn |
|---|---:|---:|---:|---:|
| selic | 53.23% | 41.74% | 39.184 | 47.838 |
| fixed | 13.25% | 16.21% | 9.751 | 18.575 |
| ipca | 24.78% | 26.82% | 18.244 | 30.740 |
| payout | 8.74% | 6.79% | 6.435 | 7.777 |
| reserve | 0.00% | 8.44% | 0.000 | 9.670 |

New [Tesouro Reserva](https://www.tesourodireto.com.br/tesouro-reserva) has distinct access and liquidity arrangements and Selic-linked remuneration; keep separate from ordinary Tesouro Selic. Program selection changes (payout securities, Reserva availability, offers/withdrawals, distribution channels) are ordinary rivals to preference changes. Conventional Selic cash purchases grew despite falling share; including Reserva the 2026 combined sale share is 50.18%, but that arithmetic grouping is not behavioral equivalence. Do not infer new product demand from an assumption about individual risk preferences.

## Event-window comparison

Equal five candidate reference dates before and five after each decision, excluding decision date. Meeting 265 (2024-09-18) unavailable: sales:2024-09-25. 62 complete windows, 53 exact base0 decisions, nine nonzero. Historical settlement is not order time: post-event cash could result from pre-event orders; release vintages and timing differ from yields and survey clocks. Presence of another reported issue on date does not verify a missing family/issue had no activity. No imputation of whole-program missing dates.

Mean reported five-day sales R$1.114bn before vs 1.109bn after, early R$0.630bn vs 0.644bn. Change in net voluntary cash divided by total sales+early cash across both windows (percentage points): mean −0.466, mean absolute 4.000, 30 positive / 32 negative. Exact group mean −0.739 (53); nonzero +1.143 (9); excluding 2020 −0.175 (54). Small uneven groups. Mean absolute sales-share changes: conventional Selic 4.751pp, IPCA 3.880pp, fixed 2.109pp. Signed means Selic +0.214pp, IPCA −0.410pp, fixed +0.170pp. No uniform direction, compositional identities, concurrent news, seasonal cash and institutional constraints. Net change correlations with prior base0 discrepancy +.192, short offered-yield change +.131, long +.023; excluding 2020 +.210, −.099, −.205. Weak and regime-sensitive; no causal mediation, trading prediction or astro fit. Share correlations and groups retained in summary, not selected by magnitude. Do not interpret contractual payments as voluntary withdrawal.

## Same-security price vs quantity

Use prior short/long nominal security identities, require all ten dates have positive recorded quantity/value for the same side and issue, no filling. V=PQ with P=V/Q effective period-average observed cash per unit. Exact symmetric identity ΔV = mean(P)ΔQ + mean(Q)ΔP. These are changes in settled cash, not price returns; quantity is not number of investors or orders. Do not pool raw units across issues. Eligibility and dominance:

| Comparison | Complete event windows | abs(quantity component)>abs(price component) |
|---|---:|---:|
| long_early | 62 | 60 |
| long_sales | 59 | 59 |
| short_early | 62 | 62 |
| short_sales | 2 | 2 |

Quantity component dominates 183/185 eligible side/issue comparisons (overlapping, not independent). Short sales support is only 2/62, whereas early-redemption support 62/62; ordinary issue supply/availability and missing recorded row are plausible reasons, no claim of absence of demand. Long sales 59/62; do not compare unequal support as proof of preference for duration. Source-key aggregation preserves 11 extra rows, effective price is ratio, no claim to recover each execution.

## Human-mediated architecture and continuation

Actual settled financial allocation is independently observed beyond forecasts and quoted yields; it is not direct measurement of beliefs, motives or individuals. Choices are constrained by available product, maturity, existing holdings, liquidity, settlement, pricing, budgets, contractual payments and institutions. Actual risk-bearing requires exposure/holdings denominator and choice set. Next qualify Treasury outstanding stock and holder-base aggregates to distinguish flows vs exposure change, redemption propensity relative to eligible outstanding exposure, new issue/product availability, stock revaluation and contractual schedules; link only aggregates with compatible dates and units, not investor records. Preserve previous DI/IRS licensing/clock and frozen equity gates; no new sky classification or fit on spent panel. Separate Western and Vedic symbolic hypotheses and actual human-state evidence. No new required runtime.
