# Subjective experience and the cost of behavioral adaptation

As of 2026-12-07. Follow [longitudinal human judgment and behavioral adaptation](../longitudinal-behavioral-adaptation/README.md), base f6511f368ef20463a44101c7879c7d5e7cb04585. **Executed new weighted public survey reanalysis, paired annual panels, actual reported bill-payment actions, and independent collection-window geometry.** No causal estimate of adaptation cost, transaction-verified consumption or celestial effect. Investigate whether realizing the same coarse financial obligation can coexist with differing experienced constraint and resource use. This is not another Skill or a new statistical workflow requirement.

## 1. Sources, acquisition and qualification

Board of Governors of the Federal Reserve System, Survey of Household Economics and Decisionmaking [dataset] (Washington: Board of Governors, 2024, 2025, 2026), [DOI 10.17016/datasets.002](https://doi.org/10.17016/datasets.002). Use [public-use files and update notices](https://www.federalreserve.gov/consumerscommunities/shed_data.htm), questionnaires and tabulations [2023](https://www.federalreserve.gov/publications/2024-supplemental-appendixes-report-economic-well-being-us-households-2023-appendix-a.htm), [2024](https://www.federalreserve.gov/publications/2025-supplemental-appendixes-report-economic-well-being-us-households-2024-appendix-a.htm), [2025](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-a.htm), [2023 responses](https://www.federalreserve.gov/publications/2024-supplemental-appendixes-report-economic-well-being-us-households-2023-appendix-B.htm), [2024 responses](https://www.federalreserve.gov/publications/2025-supplemental-appendixes-report-economic-well-being-us-households-2024-appendix-b.htm), [2025 responses](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-b.htm). Codebooks [2024](https://www.federalreserve.gov/consumerscommunities/files/SHED_2024codebook.pdf), [2025](https://www.federalreserve.gov/consumerscommunities/files/SHED_2025codebook.pdf). [2025 methodology](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-description.htm) explicitly authorizes within-source longitudinal linkage using its public case identifier and prescribes panel weights; cross-section uses weight. Use neither demographic profiling nor external identity linkage. No raw source rows, identifiers, or respondent files published.

Direct local acquisition failed DNS. [Protocol](PROTOCOL.md) committed before new outcomes. [First hosted attempt](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47806443436) failed at exact shared-ID/positive-weight equality after loaders passed. The [scope correction](PANEL-AMENDMENT.md) uses the documented positive-weight subsets only, with reconciliation against codebook positive counts and all weighted IDs present in prior files; not imputed weights. [Successful actual run 47806675492](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47806675492), job 146586262202, source a914c31d2d9bcf28f625c9c23323a74d69016aff. Python 3.11 standard library, no added runtime dependency. [Exact parsed aggregate output](aggregate-result.json) retains archive and member SHA-256, all selected marginals and imputation counts, denominators, weighted numerators, group rates, panel linkage counts, and sensitivity results. Files current as retrieved, not authenticated original publication vintages.

| Year | Source rows | ZIP bytes | CSV member |
|---|---:|---:|---|
| 2023 | 11,400 | 3,159,819 | public2023.csv |
| 2024 | 12,295 | 3,787,684 | public2024.csv |
| 2025 | 12,934 | 4,676,794 | public2025.csv |

36,629 annual records, not unique people. All 18 published rounded price-response marginals reproduced to 0.6pp tolerance. 2025 EF5C/EF5D exact unweighted codebook counts and conditional EF8 routing verified; no missing or out-of-universe answers silently converted to no. Public values include publisher-imputed answers. All selected imputation flags present; e.g. 2025 B0_c 84, B1_b 78, EF5C 49, EF5D 76, EF8 selected items 145 each flagged. A sensitivity excludes any publisher-imputed selected variables for the bill-state or paired paid-bill contrasts; it is a different selected population, not a formal missing-data correction. Main results weighted descriptive; no design-based variance, hypothesis tests or causal adjustment. Low cumulative response rate (2025 4.1%), measurement/coverage and panel selection remain even after weighting; the unit is respondent, not distinct household, and answers can include spouse/partner circumstances. No private survey/credit-bureau merge or use of respondent dates of birth.

## 2. Material achievement can conceal experienced difficulty

2025 new EF5D is asked only if EF5C=1 (all non-credit-card bills paid in full in the previous month). Three mutually exclusive states:

| Payment state | Raw n | Weighted share of all respondents |
|---|---:|---:|
| Paid all, no difficulty | 9,526 | 72.18% |
| Paid all, reported difficulty | 1,609 | 12.59% |
| Not all paid | 1,799 | 15.23% |

Among those reporting full payment, 14.85% reported difficulty. EF5D is out of universe for incomplete-payment respondents, not a negative answer. Full payment does not establish punctual payment, equal obligation amounts, absence of credit-card borrowing or equal resource capacity.

Weighted percentages, same groups:

| Item | Paid/no difficulty | Paid/difficulty | Not all paid |
|---|---:|---:|---:|
| Getting by / difficult | 13.36 | 65.86 | 60.01 |
| Worse off vs year ago | 20.27 | 53.90 | 42.23 |
| Prices worsened finances | 51.83 | 80.45 | 66.12 |
| Concern money won't last: completely/very well | 24.19 | 68.26 | 51.88 |
| Finances control life: always/often | 16.57 | 57.95 | 43.90 |
| No three-month fund | 32.05 | 76.17 | 82.18 |
| Spending exceeds income | 11.25 | 39.46 | 35.58 |
| Reduced savings or increased borrowing for prices | 35.27 | 77.83 | 60.27 |
| Worked more/another job for prices | 11.94 | 35.53 | 25.96 |

B2 and B3 are reported financial-management appraisal and relative condition; INF4 is perceived price effect over a year; B0_c expresses concern money will not last (completely/very well describes situation); B1_b often/always feels finances control life. They are not a clinical anxiety, affect-intensity, income, balance-sheet or real consumption measure. The difficulty/full-payment group is more worried than the incomplete-payment group despite less frequent lack of a three-month buffer. This counterexample refutes a simple monotone ranking of these *reported group averages* by payment completion. Do not interpret the direction as evidence that successful payment makes people worry more or that nonpayment relieves worry. Different obligations, previous resources, exposure, coping and selection can produce the differences. Source-imputation-excluded groups n=9,200/1,540/1,685 (same table order) retain strong-worry shares 24.04/68.94/52.82 and finances-control-life 16.50/58.27/44.58. Missingness sensitivity supports the descriptive contrast, not identification.

### Reported compensating actions within the month

EF8 is asked of paid/difficulty and incomplete-payment groups, not paid/no difficulty. These are multiple-response items; each weighted denominator is its own eligible payment group, not the whole population. Do not add item percentages. 2025 question wording:

| Action | Paid/difficulty | Not all paid |
|---|---:|---:|
| Paid a bill late | 39.46 | 44.23 |
| Negotiated lower payment or more time | 13.70 | 18.39 |
| Cut other expenses | 56.92 | 40.53 |
| Increased income (e.g. overtime or extra job) | 14.21 | 10.70 |
| Used savings/retirement | 25.64 | 12.34 |
| Credit card to repay over time | 26.75 | 20.30 |
| Borrowed/received money from friends/family | 21.54 | 21.84 |
| Another loan | 6.02 | 6.84 |
| Sold/pawned belongings | 11.14 | 12.33 |

Among paid/difficulty respondents, 67.71% reported at least one of EF8_d–i (increasing income, using savings/retirement, borrowing/received support, credit or asset sale), versus 55.15% among incomplete payers. No common measurement scale, dollar amount, working hours or counterfactual cost. The EF8_d wording is increased income, with overtime/extra job as examples, not necessarily extra labor for every selected response. In particular, 39.46% of full-payment/difficulty respondents report late payment: completion need not imply timely payment. The monthly actions do not establish which action enabled which bill payment, or whether it occurred before the obligation was realized. Other actions have separate financial consequences: reallocating consumption, consuming liquid assets, deferring credit-card repayment, changing earnings, using transfers or new credit. These may improve current liquidity and change future repayment capacity; no issuer exposure, net asset change, causal estimate or exact monetary transfer observed. The separate INF3 annual questions report price-attributed behavior, not identical monthly bill coping. INF3_c reduced savings may include reduced contributions, not necessarily asset drawdown; EF8_e more directly reports use of reserves.

In 2025, both postponement of a major purchase because of price increases (INF3_e) and earlier large purchases in anticipation of price rises (INF5) are reported by 1,360 respondents (10.99% weighted). This shows opposing forms of action can coexist in the same reported period, not that the same purchase was both accelerated and delayed. Different opportunities and constraints matter more than a uniform narrative that inflation expectations make all spending rise or fall.

## 3. Broader annual case and within-person changes

Predefined annual subgroup: I20 spending no greater than income in the preceding month, EF5C all non-credit bills paid, and I21_b reported monthly *nominal* spending not lower than a year earlier. This is a coarse favorable nominal position, **not** equal or maintained real consumption, income, resources, quality, or uninterrupted stability.

| Year | All n | All getting by/difficult % | All price effect worse % | Selected n | Selected reduced savings/borrowing % | Selected extra work % |
|---|---:|---:|---:|---:|---:|---:|
| 2023 | 11,400 | 27.81 | 64.63 | 7,515 | 40.12 | 12.81 |
| 2024 | 12,295 | 27.13 | 59.61 | 8,142 | 38.37 | 13.87 |
| 2025 | 12,934 | 27.07 | 57.61 | 8,497 | 36.66 | 13.16 |

Selected 2025 subgroup n=8,497. Define four observed combinations of reduced savings or increased borrowing and extra work attributable to prices; not a cost index. The first category does not rule out switching products, cutting consumption or deferral.

| Profile | n | Getting by/difficult % | Money worry % | Finances control life % | No 3-month fund % |
|---|---:|---:|---:|---:|---:|
| Neither selected action type | 5079 | 6.91 | 13.60 | 9.14 | 25.77 |
| Additional work only | 345 | 18.52 | 32.85 | 28.40 | 37.98 |
| Reduced savings/borrowing only | 2403 | 25.69 | 41.37 | 28.80 | 43.56 |
| Both | 670 | 40.46 | 55.66 | 42.89 | 57.64 |

Comparable 2023 and 2024 subgroup tables in the exact result show similarly higher hardship/limited buffer rates among those reporting both types of actions. Annual cross-sections cannot establish within-person change.

### Authorized linked panels

| Adjacent surveys | Shared IDs | Usable weighted matches | Shared but no positive weight | Positive weights missing earlier record | Maintained nominal position n |
|---|---:|---:|---:|---:|---:|
| 2023–2024 | 4,018 | 4,015 | 3 | 0 | 2,291 |
| 2024–2025 | 4,420 | 4,419 | 1 | 0 | 2,535 |

8,434 matched adjacent-year observations, not distinct people across both intervals; 4,015 and 4,419 equal codebook positive-weight counts, sums 4,014.998 and 4,419.001. Do not conflate the 2024 older case-ID tabulation of 4,039 with the current observed shared-ID set of 4,018. The reason for the historical ID-tabulation difference is unestablished; the analysis uses the current revised public files, all documented weighted records matched, not an invented repair. Panel subgroup requires both observed months to satisfy paid-bill/nondeficit conditions and later I21_b nondecreasing nominal spending; not continuous history.

In 2023–24 selected panel n=2,291, 33.15% report later reduced savings/borrowing and 9.59% extra work; in 2024–25 n=2,535, 32.50% and 10.80%. In the latter, strong worry overall 23.77% to 23.45%, yet 26.81% move toward stronger concern on its ordinal scale. In its later neither-action profile, strong worry 16.29% to 13.42% (n=1,637); in later both-action profile 45.09% to 52.44% (n=159). Already different prior states, not an effect of adaptation. Prior/later and transition outcomes in result retain improving, deteriorating, persistent, and newly reported states, rather than present group difference as a change in every person.

The 2024–25 stronger comparison: 3,556 respondents report full payment in both reference months. Later EF5D distinguishes 3,194 without difficulty and 362 with difficulty. Weighted percentages:

| Item | No difficulty 2025 | Difficulty 2025 |
|---|---:|---:|
| Getting by/difficult 2024 | 13.44 | 59.39 |
| Getting by/difficult 2025 | 12.15 | 65.80 |
| Financial-management rating worsened | 15.22 | 30.75 |
| Strong money worry 2024 | 25.66 | 62.82 |
| Strong money worry 2025 | 23.90 | 73.01 |
| Finances control life 2024 | 17.13 | 53.80 |
| Finances control life 2025 | 15.01 | 59.17 |
| No 3-month fund 2024 | 31.46 | 72.16 |
| No 3-month fund 2025 | 30.00 | 75.02 |
| Reduced savings or increased borrowing 2024 | 37.23 | 69.87 |
| Reduced savings or increased borrowing 2025 | 33.66 | 78.31 |

Among each group's respondents without strong worry at baseline, newly reporting strong worry is 12.04% vs 52.94% (divide weighted joint transition rate by weighted baseline-not-strong share); among baseline three-month-buffer holders, losing that buffer is 10.72% vs 34.36%. Both are conditional descriptive transitions, not causal risks or counterfactual treatment effects. The groups differ considerably before the later bill report. Conditioning on paying at both waves also selects on later outcomes. Baseline grade distributions, age, resources, health, changed household composition, actual bills and other omitted conditions can affect transitions; no matched control or causal interpretation. 2024 did not measure the same paid/difficulty item, so do not claim onset of bill difficulty. Nonimputed complete-panel sensitivity n=3,025/329 has prior strong worry 25.42/62.35 and later 23.68/74.55. This preserves the direction, with selection caveats.

## 4. Explanatory development and financial translation

The earlier [verified retail purchase study](https://www.federalreserve.gov/econres/notes/feds-notes/tracking-consumer-sentiment-versus-how-consumers-are-doing-based-on-verified-retail-purchases-20250424.html) used survey responses and actual retail receipts to study consumer sentiment and adaptation; the SHED data directly exercise a different measurement opportunity: completion of obligations alongside reported difficulty and compensating actions. We do not possess the proprietary purchase data and cannot link the two populations. The complementary observations distinguish reported financial condition, actual reported acts, burden, and subsequent vulnerability. A household may meet today's obligation through reduced other purchases, earnings effort, savings use or additional debt; effects differ on vendor sales, credit/deposits, cash and financial exposure. In a BBAS3/PETR4 inquiry one would separately source particular purchase volumes, credit originations and later delinquencies, fuel demand, household income/debt, price pass-through and issuer accounting. Do not multiply these US respondent rates into Brazilian company figures. Equal nominal purchase or payment status does not establish equal well-being or resource sacrifice. No scalar adaptation-cost score or psychological diagnosis justified.

This changes the portable [judgment and action reference](../../skills/astrofinancial-sensemaking/references/judgment-action.md) substantively: compare realized outcomes with compensating action and residual conditions; qualify question routing and linked populations; retain multiple forms of burden without equating them. No new Skill or package architecture.

## 5. Independent symbolic geometry and its observation boundary

Prior Western hypothesis concerned Mercury's discernment/communication and Saturn's symbolic obligation; Moon is a distinct Western lens for felt security or experience. Independently Vedic Budha, Chandra and Shani suggest questions about discernment, experience and obligations in their own tradition. Use those preexisting thematic choices to examine whether the field windows can support a consistent exposure, not to associate observed group outcomes with selected configurations. The source field periods: [2023 Oct 20–Nov 5](https://www.federalreserve.gov/publications/2024-economic-well-being-of-us-households-in-2023-executive-summary.htm), [2024 Oct 18–31](https://www.federalreserve.gov/publications/2025-economic-well-being-of-us-households-in-2024-description-survey.htm), [2025 Oct 17–28](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-description.htm). 2023 most responses were in October. Exact person-level interview date/time not qualified, and the monthly/annual action questions concern other intervals.

[Exposure calculator](exposure.py) executed locally with Swiss Ephemeris 2.10.03 Moshier apparent geocentric, UTC approximating UT; 6h samples from 00 UTC on first local collection date through 12 UTC on day after last local collection date, enlarged bounds rather than asserting exact local instants. Western tropical nearest major aspect (0/60/90/120/180°), residual ≤3°; independent Lahiri sidereal Shani full 3/7/10 sign-count Drishti to Budha/Chandra. Returned ephemeris flags and 12 partition identities checked. These are sampled grid counts, not exact continuous duration, empirical exposures or person charts.

| Window | Samples | W Mercury–Saturn active | W Moon–Saturn active | V Shani→Budha | V Shani→Chandra |
|---|---:|---:|---:|---:|---:|
| 2023 | 71 | 14 (trine) | 9 | 1 | 9 |
| 2024 | 59 | 15 (trine) | 6 | 12 | 16 |
| 2025 | 51 | 20 (trine) | 8 | 0 | 20 |

Western Moon aspect types vary within each field window and active/inactive states alternate. In Vedic geometry Shani stays Aquarius in 2023/24 and Pisces in 2025; Budha moves between Libra and Scorpio in all three windows, Chandra spans multiple rashis. A sign-count contact is not a Western degree aspect. No Budha-directed contact in sampled 2025 does not establish absence of every astrological factor. Even a stable placement shared by an entire annual survey is a time-level characteristic; three field periods (two transitions) cannot identify a sky main effect from year/season/macroeconomic circumstances. No arbitrary chart assigned, no houses, natal exposures, Dasha, exact event root or psychology inferred. [Compact geometry summary](exposure-summary.json) retains all sampled state counts; full local output SHA-256 28cf372699c0156b8dabc1830d07dcb4ce655f92f47fb611c972701d07bc8696. A prospective study would need observed timing corresponding to measured action and appraisal, multiple independent time episodes, ordinary contextual baselines and reserved evaluation; neither these annual responses nor the prior SCE waves qualify. E0 symbolic hypotheses only. No astrofinancial prediction or causal mediation established.

## 6. Verification and disposition

Three source downloads and schema/weight/marginal/routing checks executed in one successful hosted run after a failed qualification attempt; software self-test passed. Connector-side 2,783 aggregate checks of rate bounds, weighted numerator/denominator identities, exhaustive partition counts/weights/numerators, total coverage and action denominator reconciliation. No independent recomputation from raw files or survey variance analysis. Exact parsed result preserved, full local geometry replay and compact summary verified by blob identity. Run from checkout using Python 3.11 and network access: python research/subjective-cost-adaptation/study.py; use --self-test for software controls or --local-dir with 2023.zip, 2024.zip, 2025.zip matching retained archive hashes. A changed source needs qualification, not a claimed identical replay. Geometry optional research-only Swiss Ephemeris 2.10.03 binding. Temporary hosted research workflow and exclusion of standard push validation were restored to the original final tree; no full CI, package or independent review claim.

Same-context Development Strategy Review: retain the stronger bill-payment contrast and actual weighted longitudinal evidence, preserve preexisting vulnerability, routing and publisher-imputation limits. Do not claim the measured actions caused payment or worry, observed equal consumption, verified time/amount of burden or continuous payment over a year. Geometry supports a non-evaluability judgment, not a tested celestial effect. The bounded inquiry is realized; human subjective cost remains only partly measured (effort, foregone alternatives, and verified resources unobserved). Next value-producing responsibility, conditional on qualifying data, is to examine the different actual material channels (labor income, savings, borrowing, substitution, transfers, deferral) and consequences using recorded quantities or linked institutional data rather than another conceptual layer. No protected merge or release.
