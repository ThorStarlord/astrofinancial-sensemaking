# Market repricing, real yields and information effects

Status: two executed conventional historical inquiries, actual Treasury offered yields and same-tenor nominal/real inflation compensation, independent arithmetic replay. Not a market-implied DI/IRS target/path surprise series, identified policy/information shock, investor psychology or astrofinancial outcome validation. As of 2026-12-01. Resume v0.5.13 `ee04e3795e317f3c661b7159f46af3cc2adaebd9` ([canonical validation](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46726149016)). Reuse the 63 decision identities, survey and index/FX event records from [expectation revision](../expectation-revision/README.md) without changing them.

## Qualification and execution

The [Bolhuis/Das/Yao author data page](https://sites.google.com/site/mabolhuis/data) makes its monetary-surprise dataset free for academic purposes, other purposes require contact. Its [published method](https://www.elibrary.imf.org/view/journals/001/2024/224/article-A001-en.xml) distinguishes announcement-window market-rate surprises and information effects; use the method as a reference, not unqualified data. No download, raw rows, derived analysis or product redistribution of that dataset. Neither DI futures nor IRS data rights, matching tenor forwards or high-frequency event clocks are qualified. Original market-surprise question remains not evaluable.

Separate source: [Treasury Direto offered rates](https://www.tesourotransparente.gov.br/ckan/dataset/taxas-dos-titulos-ofertados-pelo-tesouro-direto), CKAN package df56aa42-484a-4a59-8184-7676580c81e3, resource 796d2059-14e9-44e3-80c9-2d9e30b405c1, ODbL. [Dictionary](https://tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/resource/1a8eb2e3-4902-4a38-a1eb-6410f23d90de/download/Taxa.pdf) pages 1–2 inspected: redemption-only nominal and IPCA-indexed issues distinguished from coupon issues; purchase and redemption offered morning yields, quoted to two decimal places in percent; corresponding purchase/redemption prices use D+1 settlement, base price D0. The file's reference date is not a verified time of availability. Official description says release on the next business day after secondary-market close and revisions possible. Do not infer contemporaneous archival availability, exact quote minute, actual price execution, institutional wholesale spread or historical vintage.

[Original protocol](PROTOCOL.md) frozen at bc00e1870775460f9de393a364f91634a8509d9e; [actual run 46765892996](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46765892996), job 143066342993. Exact active CSV 14,737,119 bytes, SHA256 196b4c5ee04ceb96c37d8a6fc09cb8935796452101b506e9f0377205f98d6d09, current source dates 2004-12-31–2026-11-30, 179,174 rows across eight families. In 2019–Nov 2026 selected 9,786 exact Tesouro Prefixado rows, all valid, 1,972 dates, all 1,970 candidate BVMF sessions present plus 2019-01-25 and 2019-07-09 outside that calendar. Preserve these date discrepancies, do not call them erroneous source records. All 63 decision dates and adjacent candidate sessions covered. [Source receipt](source-receipt.json), [63 event rows](event-rows.json), [summary](summary.json). Independent JavaScript [replay](replay.mjs) checks 3,301 scalar comparisons from the retained event data and prior expectation data, including event identity, maturity days, arithmetic midpoint, side/spread identities, slope, grouped statistics/correlations and sign quadrants. Not an independent data source.

Decision t morning vs next candidate session a morning, compare previous candidate b morning to t morning; includes decision-day trading before announcement, overnight and concurrent news. [BCB Resolution 61/2021, art.7](https://www.bcb.gov.br/estabilidadefinanceira/exibenormativo?numero=61&tipo=Resolu%C3%A7%C3%A3o+BCB) specifies announcement at or after 18:30 after ordinary meeting; [2021 calendar communiqué issued in 2020](https://www.bcb.gov.br/estabilidadefinanceira/exibenormativo?numero=35834&tipo=Comunicado) originally stated after 18:00. No actual minute for all historic meetings or morning quotes authenticated, so the reference-date windows are not isolated event shocks. Earlier index close and FX reference-date comparisons have different clocks; do not call simultaneous. No change to original frozen equity or prospective records.

## Nominal offered-yield repricing

Match the same maturity across b,t,a; selected short 365–1095 calendar days (actual 376–880), long 1096–2557 (actual 1429–2483); all 63 also have all six required t-through-a5 quotes for fixed maturities. Quote midpoint is an arithmetic yield midpoint, not traded mid or return. Both sides agree in movement direction for all 63 short and 63 long selections, and all 378 inspected spread observations (3 dates x 2 x 63) equal 12 bp. This fixed offered spread does not measure liquidity or investor transaction cost. Constant-tenor interpolation at 730/1460 calendar days between nearest maturities, identical pair at b,t,a, gap <=1096 days, no extrapolation. Meeting 244 (2022-02-02) lacks 1460-day bracket (longest common nominal maturity 2026-01-01, 1429 days); retain 62/63. Calendar-day tenor not settlement duration or arbitrage-free fitted curve.

Mean absolute annual quoted yield changes in ordinary basis points:

| Measure | n | b→t | t→a | after larger | t→a5 |
|---|---:|---:|---:|---:|---:|
| short | 63 | 6.38 | 12.76 | 46/63 | 17.89 |
| long | 63 | 9.29 | 12.71 | 34/63 | 24.03 |
| tenor730 | 63 | 7.53 | 12.75 | 43/63 | — |
| tenor1460 | 62 | 8.99 | 13.25 | 40/62 | — |
| slope | 63 | 5.67 | 10.14 | 43/63 | — |

Slope is longer minus shorter chosen yield, not isolated target/path factors. Shorter quote movement 12.76bp vs 6.38bp, 46/63 greater across decision window; longer 12.71 vs 9.29bp, 34/63. For 54 exact base0 survey decisions short post mean abs 9.85bp, long 11.43bp; nine nonzero discrepancies short 30.22bp and long 20.44bp. Base0 signed survey discrepancy/short yield correlation −.199 full, +.055 excluding 2020; long −.246 and −.103. Signed next-target median a5 revision vs short/long next-morning yield r .003/−.024 full, −.030/−.060 excluding 2020. Short yield vs index close-change r .006 full, −.343 excl 2020; long .136/−.064. Base1 short discrepancy r .070 in 45 matched cases; unequal periods and composition, no superiority claim. Nominal yield movements are not reducible to prior survey discrepancy or observed median updating. Retain group sizes, weak/reversed correlations, and no fit/significance/causation.

| 2026 decision | Base0 discrepancy bp | Base1 bp | Short change bp | Long bp | Slope bp | IBOV change % | FX change % |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-01-28 | 0 | 0 | -15 | -11 | 4 | -0.85 | 0.23 |
| 2026-03-18 | 0 | 0 | 16 | 34 | 18 | 0.35 | 0.91 |
| 2026-04-29 | 0 | 0 | 4 | 9 | 5 | 1.38 | -0.20 |
| 2026-06-17 | 0 | 0 | 19 | 37 | 18 | -0.10 | 1.90 |
| 2026-08-05 | 0 | 0 | 8 | 10 | 2 | -1.23 | -0.27 |
| 2026-09-16 | 0 | 0 | -4 | -15 | -11 | 0.24 | -0.01 |
| 2026-11-04 | 25 | 0 | -17 | -20 | -3 | -0.82 | -0.29 |

November 4, 2026 actual hold 13.75%, base0 expected 13.50%, base1 13.75%; following morning short −17 bp, long −20 bp, slope −3. This contradicts a deterministic rule from positive survey discrepancy to rising yields, not evidence that the announcement caused easing or that investors foresaw a particular future. Next actual decision unknown; December protocol unchanged.

Sign counts for shorter-yield vs index close change: opposite signs 40, same signs 23, zero 0; longer: opposite 25, same 35, zero 3. The time windows differ and the equity series participates in defining these descriptive quadrants. Never relabel them as identified monetary/information shocks or test an outcome against a category constructed from that outcome. [Jarociński and Karadi (2020)](https://doi.org/10.1257/mac.20180090) use high-frequency rate/equity co-movements with structural sign restrictions; [Bauer and Swanson (2023)](https://doi.org/10.1257/aer.20201220) challenge the information interpretation with shared public news and survey evidence. Policy-rule misperception, prior public news, risk appetite, term premium and contemporaneous material shocks remain alternatives. Our actual observations do not reproduce either research design.

## Separate real-yield and inflation-compensation extension

[Supplemental protocol](REAL-YIELD-PROTOCOL.md) frozen at f36a0578ece80bf3936a36e25240957132d7ae3e **after observing nominal results but before inspecting real-yield outcomes**. [Actual run 46767359861](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46767359861), job 143071524215, successful, same CSV digest and metadata digest, 9,146 exact zero-coupon IPCA+ rows, 1,972 dates, all valid. 63 original nominal event records reproduced exactly from source, retained interpolated nominal changes rechecked where real brackets eligible. [Receipt](real-source-receipt.json), [event rows](real-event-rows.json), [summaries](real-summary.json), [independent arithmetic replay](real-replay.mjs) 6234 scalar checks. No raw quote panel persisted.

Same calendar tenor 730,1095,1460,1825 days with each family's closest bounding pair unchanged at b,t,a. Primary both max gap 1096 days; sensitivity only real max gap 1827, nominal cap unchanged. No extrapolation or bond substitution. At each reference date annual log gross rate N=10000 ln(1+n/100), R=10000 ln(1+r/100), C=N−R. For each change, delta N = delta R + delta C exactly (tolerance 1e-9 in Python). C is log inflation compensation between interpolated offered yields, not directly measured expected inflation, not real policy rate, not term-premium decomposition. Risk premia, liquidity, convexity, indexation lag/seasonality and cash-flow/curve differences remain. See [BCB Working Paper 359](https://www.bcb.gov.br/pec/wps/port/wp359.asp?frame=1&idiom=I) and [BCB WP460](https://www.bcb.gov.br/pec/wps/port/wp460.asp?frame=1&idiom=P) for distinct inflation compensation decompositions and short-horizon indexation challenges; [BIS discussion of break-even rates](https://www.bis.org/publications/disentangling-drivers-recent-shifts-break-even-inflation-rates). Not replications.

Mean absolute change in **annual log-gross basis points**, within each eligible same-tenor subset; unlike arithmetic bp above, absolute component means need not add. "Real larger" counts abs(delta R)>abs(delta C) after. 

| Tenor days | Max real gap days | n | Nominal b→t / t→a | Real b→t / t→a | Compensation b→t / t→a | Real larger |
|---:|---:|---:|---:|---:|---:|---:|
| 730 | 1096 | 32 | 6.12 → 9.37 | 3.63 → 5.22 | 5.21 → 5.76 | 12/32 |
| 730 | 1827 | 32 | 6.12 → 9.37 | 3.63 → 5.22 | 5.21 → 5.76 | 12/32 |
| 1095 | 1096 | 38 | 7.54 → 10.84 | 3.23 → 6.02 | 5.26 → 6.13 | 18/38 |
| 1095 | 1827 | 42 | 7.57 → 11.34 | 3.58 → 6.27 | 5.06 → 6.26 | 20/42 |
| 1460 | 1096 | 34 | 8.22 → 9.67 | 4.29 → 5.93 | 5.19 → 5.10 | 21/34 |
| 1460 | 1827 | 40 | 7.96 → 10.78 | 4.47 → 6.17 | 4.72 → 5.76 | 23/40 |
| 1825 | 1096 | 17 | 9.57 → 17.82 | 6.02 → 10.80 | 4.54 → 7.79 | 8/17 |
| 1825 | 1827 | 23 | 8.58 → 17.85 | 5.81 → 10.13 | 3.84 → 8.28 | 10/23 |

Strict 2y/3y/4y/5y coverage 32/38/34/17; wider real bracket sensitivity 32/42/40/23. 2y and 3y have no 2020 primary support; 4y three of 34 in 2020, 5y seven of 17. For 2026 strict 5/3/0/0; sensitivity 5/7/6/6. At 4y, mean real change 4.29→5.93 log bp, compensation 5.19→5.10 on 34 matched cases; after removing 2020 n31, real 3.83→6.06, compensation 5.41→5.26. At 2y, real 3.63→5.22 and compensation 5.21→5.76. No universal predominance; different subsets and interpolation, wider coverage is not higher precision. Exact/nonzero sample groups and missing reasons preserved in full summary, do not pool overlapping tenors or compare across unequal support. Arithmetic decomposition is not identification of monetary and informational effects. No inference about individual investor psychology or astrology.

## Human-mediated interpretation and next responsibility

A person interprets policy news in relation to prior expectations, actual opportunities, constraints, risk and alternative scenarios. Institutions aggregate actions; quoted financial valuation is a different observed object. An independently measured change in desired real return or inflation belief, individual order/action, and market-clearing/institutional transmission would be necessary to establish a specific bridge. Preserve Western tropical and Vedic Lahiri interpretations separately; earlier reference geometry remains symbolic, not evidence of these causal channels. No extra chart or fit on the spent panel.

Select observed risk-bearing and allocation as the next responsibility rather than more proxy correlations: [Treasury sales](https://www.tesourotransparente.gov.br/ckan/dataset/f0468ecc-ae97-4287-89c2-6d8139fb4343), [redemptions](https://www.tesourotransparente.gov.br/ckan/dataset/f30db6e4-6123-416c-b094-be8dfc823601) and [operations](https://www.tesourotransparente.gov.br/ckan/dataset/78739a33-4d2f-4e35-88fd-65f1ccbe81c4) advertise ODbL aggregate flows by issue/maturity and cash date. Qualify official schema, coverage, prices vs quantities, sales from Treasury viewpoint, voluntary early repurchases vs maturities/coupons and publication/settlement clocks; actual purchases and redemptions not mere quote responses. Match exposures and availability, no inferred unique subjects, no investor-level dataset linkage, no private profiling. These sources have been located, not acquired in this release. Keep DI/IRS qualification independently open. No changes to required portable runtime.
