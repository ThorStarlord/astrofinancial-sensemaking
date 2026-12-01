# Human-mediated financial transmission

## Decision and scope

Continue the [human-mediated investigation](../human-mediated/README.md) by examining actual role-based financial exposure and two ordinary economic links, not by testing additional astrological features on the spent Focus partition. Collective behavioral expression, psychological emergence and institutional agency are distinct. Preserve the prior negative result, corporate event atlases and frozen financial protocols.

The [portable behavioral-transmission method](../../skills/astrofinancial-sensemaking/references/behavioral-transmission.md) introduces cohort composition, market clearing, role constraints and separate expectation/decision/outcome clocks. [Mechanism designs](MECHANISM-DESIGNS.md) retain concrete bank/oil mechanisms and distinct shared-sky, natal-interaction, belief-framing and corporate-event designs. The latter are research designs, not experiments with human participants.

## Actual execution

[Protocol](PROTOCOL.md) committed before retrieving CFTC outcomes at [06730222](https://github.com/ThorStarlord/astrofinancial-sensemaking/commit/0673022277207970ec787ac0db9b1cfba743ebca). [First run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46566672448) successfully qualified the CFTC fields and position data, then failed before model fitting at HTTP 502 from BCB's SGS acquisition. The bounded retry used the identical source route and unchanged protocol, printed qualified CFTC descriptive evidence before the subsequent requests, and checked all previous source hashes. [Successful run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46566801122), job 142367686207, source revision f4828fd1eb9e465310a042ad7dc1c2218f5455b9. The [aggregate receipt](aggregate-result.json) retains the exact queries, source/schema hashes, field names, qualification results, intervals and all four model comparisons.

- 365 weekly reference observations, 2019-01-08 to 2025-12-30; 52/year except 53 in 2024. Gaps: three 6-day, 358 7-day, three 8-day. No duplicate weeks; five exhaustive cohort net positions summed to zero in all 365 rows.
- CFTC TFF futures-only, CME Brazilian real contract market code 102741, exact market name. Open-interest-normalized net position shares, not actual trades, gross flows, psychological measurements or a matched participant panel.
- Exact reproduction of seven previous Focus and four macro response SHA-256 digests. Same 1,760 Focus dates and same prior Selic and PTAX data. No raw records retained.
- Stage A: 363 eligible rows after two initial history exclusions; 204 train, two purge, 157 later dates, 2023-01-03 through 2025-12-30. Signed net-share change for each of three roles. Stage B: 331 eligible rows, one initial-history exclusion and 33 reference dates excluded for known reporting disruption/backlog risk; 191 train, three purge/boundary, 137 later targets ending 2023-01-09 to 2025-10-13. The largest later target-date gap is 63 days. Two-week reference-to-target-start convention, not independently verified public release or historic vintage.
- Four frozen comparisons, identical baseline/augmentation rows, fixed ridge, signed outcome, block 4/12 exploratory 98.75% intervals. No astronomical feature or outcome-driven tuning.

## Descriptive results

Mean net position share (% of total open interest); weeks with consecutive reference history (207 early, 157 later). Positive = net-long BRL, negative = net-short BRL.

| Cohort | 2019–22 | 2023–25 | Mean absolute weekly change early / later (percentage points) |
|---|---:|---:|---:|
| Dealer | +9.13 | -26.01 | 8.52 / 10.05 |
| Asset manager | -10.53 | +25.01 | 8.74 / 9.81 |
| Leveraged funds | -3.20 | +2.42 | 11.29 / 7.05 |
| Other reportable | +2.58 | -3.57 | 1.53 / 2.70 |
| Nonreportable | +2.02 | +2.15 | 1.35 / 1.52 |

Dealer–asset-manager signed change correlation shifts from -0.312 to -0.724; opposite signs occur in 111/207 and 125/157 weeks respectively. Dealer–leveraged correlation changes from -0.662 to -0.389; asset-manager–leveraged from -0.481 to -0.233. Half the sum of absolute five-cohort net-share changes averages 15.72 pp early and 15.56 pp later. That is a descriptive redistribution index, not volume. These are observed role-based differences and changing exposures, not proof of different subjective experiences or collective psychological emergence. The clearing constraint, changing denominator, participant composition/reclassification, hedging, information and market regimes can account for relationships.

## Frozen comparisons

| Comparison | Train / later | Baseline MSE | Augmented MSE | Relative reduction |
|---|---:|---:|---:|---:|
| Expectations to dealer position change | 204 / 157 | 0.0220165090 | 0.0225878966 | -2.5953% |
| Expectations to asset-manager position change | 204 / 157 | 0.0151071268 | 0.0150768909 | +0.2001% |
| Expectations to leveraged-fund position change | 204 / 157 | 0.0080449807 | 0.0085283482 | -6.0083% |
| Positions to subsequent FX log change | 191 / 137 | 0.0002243672 | 0.0002636345 | -17.5014% |

All four fail the 5% practical improvement screen. The three expectation-to-position paired loss-difference intervals include zero for both block lengths. For the FX comparison, block-4 interval [-0.0000691023, -0.0000110788] and block-12 [-0.0000691352, -0.0000120959] are entirely negative. The augmentation deteriorated on this later sample; the interval is exploratory and the masked series has a reporting gap, not a calibrated causal significance test. The data do not establish the proposed transmission chain. Different populations, reporting delays, ordinary economic explanations and omitted controls remain. Do not interpret the conventional result as evidence for or against celestial influence, a general finding about position usefulness, or an individual psychological result.

## Product and next research decision

Integrate the new method as v0.5.3, with no required new runtime, no modification to existing frozen studies, and no participant recruitment. The direct-psychology and narrative-framing designs require consent, ethical review where appropriate, independent outcome measures and design/power qualification. A more useful next investigation is independently measured institutional decisions and their financial constraints, with source-qualified bank credit/funding and oil production/hedging/distribution records; a separate equity comparison requires actual adjusted histories and historical availability. Do not retune the present model or substitute currency positions for company-specific observations. Explore ordinary information events and cohort composition before any new astronomical association.

Reproduce from the repository root using Python 3.11 and pinned optional dependencies numpy==2.3.5, exchange-calendars==4.13.1, pyswisseph==2.10.3.2 (the existing Focus module imports the astronomy dependency; the new study calculates no sky features):

```sh
PYTHONPATH=skills/astrofinancial-sensemaking/scripts python research/human-mediated-transmission/study.py
```

Sources: [CFTC TFF futures only](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF-Futures-Only/gpe5-46if), [COT methodology](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm), [historical reporting announcements](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalSpecialAnnouncements/index.htm); Banco Central do Brasil Focus and SGS 432/1 (ODbL attribution as in [prior research](../human-mediated/README.md)). Only derived aggregate statistics and source fingerprints retained. Public data do not establish historical vintages; reacquisition must verify the retained hashes and stop rather than silently replace the prior data. No investment recommendation or causal mediation claim.
