# Collective subjectivity and intersubjectivity

## Research decision

Develop the missing distinction between human experience, material circumstances, social interaction, institutional action and recursive consequences. Preserve earlier [Focus](../human-mediated/README.md), [cohort transmission](../human-mediated-transmission/README.md) and [Copom authority](../agency-institutional-mediation/README.md) results. The [portable method](../../skills/astrofinancial-sensemaking/references/collective-subjectivity.md) defines individual subjectivity, intersubjectivity, collective emotional dynamics, coping, and reflexivity without presupposing celestial causation or a corporate psyche.

## Executed public-use survey inquiry

[Protocol](PROTOCOL.md) committed at [4247f790](https://github.com/ThorStarlord/astrofinancial-sensemaking/commit/4247f790d2f41494db29cef67f926226b529f5a1) before archive acquisition and joint tabulation. US Census Bureau [2023 public-use files](https://www.census.gov/programs-surveys/household-pulse-survey/data/datasets.2023.html), phase 3.10, first and last collections, chosen for common questionnaire phase rather than outcomes. [Questionnaire](https://www2.census.gov/programs-surveys/demo/technical-documentation/hhp/Phase_3-10_HPS_Questionnaire_English.pdf), pp. 16–19; [source and accuracy, phase 3.10 week 63](https://www2.census.gov/programs-surveys/demo/technical-documentation/hhp/Phase3-10_Source_and_Accuracy_Week63.pdf), pp. 3, 9, 12–13. Independent cross-sectional samples, one interview per sampled housing unit, not a linked panel. Census public-use microdata explicitly supports custom aggregate tabulations. No private records or respondent identifiers retained, no demographic profiling, linkage across waves or recruitment.

- [Schema acquisition run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46575683363), survey job 142397444021, source 82ce33161d23c2ff0596375fd51ac842dcdec4a8. Official ZIP downloads: 74,726,402 and 86,631,659 bytes. Both archive fingerprints reproduced in the actual tabulation.
- [Successful tabulation run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46575875717), survey job 142398094451, source d02afeb2039ac8ed0a712f5eaa7fb1af033924dd. Actual [aggregate receipt](survey-result.json) retains dictionary values/descriptions, URLs, SHA-256, denominator, numerators, full 4x4 distributions, code counts, missingness and uncertainty. Person weights used for adult respondents' experiences, not household-weight estimates. All 80 person replicate weights uniquely joined via documented opaque PUF record keys within each wave; no identifiers emitted or retained. SDR variance 4/80 times sum of squared replicate deviations for the five stress proportions. No hypothesis significance tests or across-wave pooling.
- Codebook limitation: both PRICESTRESS description phase lists omit 3.10, but the explicit phase 3.10 questionnaire includes the same item, published [week 61](https://www.census.gov/data/tables/2023/demo/hhp/hhp61.html) and [week 63](https://www.census.gov/data/tables/2023/demo/hhp/hhp63.html) spending table 4 reports price stress, actual PUF fields and value labels are present, and observed counts match the questionnaire's conditional structure. Record the inconsistency rather than assume all metadata is perfect. Archive schema and response codes explicitly checked. No fallback or substitution used.

| Collection | Responses | Perceived price increase + valid stress | Also valid expense difficulty | Weighted response rate |
|---|---:|---:|---:|---:|
| 61, Aug 23–Sep 4 2023 | 68,454 | 52,791 | 52,305 | 6.4% |
| 63, Oct 18–30 2023 | 79,371 | 62,638 | 62,062 | 7.3% |

Self-reported experience: share very stressed by rising prices, among eligible respondents with valid answers. Each table entry is weighted percent ± SDR standard error in percentage points (not a confidence interval); group sample sizes in parentheses.

| Expense difficulty | Week 61 | Week 63 |
|---|---:|---:|
| Not at all difficult | 10.949 ± 0.494 (18,776) | 10.901 ± 0.409 (20,778) |
| A little difficult | 38.301 ± 0.736 (15,700) | 41.021 ± 0.696 (18,449) |
| Somewhat difficult | 64.200 ± 0.875 (10,086) | 66.259 ± 0.702 (12,895) |
| Very difficult | 90.822 ± 0.596 (7,743) | 93.110 ± 0.485 (9,940) |
| All eligible valid stress, regardless of missing expense item | 45.639 ± 0.366 (52,791) | 49.961 ± 0.356 (62,638) |

A large graded descriptive relationship appears in both independent cross-sections; there is also heterogeneity within reported difficulty categories. Expense difficulty is a self-report of experienced material constraint, not externally verified resources. This cannot identify causality, a change in the same individuals, clinical stress, or transfer to another country/population. Low weighted response rates, coverage error, recall, question wording, economic and social confounders remain; replicate standard errors do not remove nonsampling bias.

### Concern, coping, and social support

Weighted percent conditional on perceived price increase, reported stress level and valid answer to each specific item. Values below show endpoints of the four stress categories; complete results and item-level missingness retained in the receipt.

| Item | Week 61 very stressed | Week 61 not at all stressed | Week 63 very stressed | Week 63 not at all stressed |
|---|---:|---:|---:|---:|
| Very concerned about price increases in next six months | 92.64 | 11.36 | 93.21 | 9.44 |
| Delay major purchases (taken or planned) | 64.91 | 13.63 | 64.99 | 11.44 |
| Increase use of credit/loans/pawnshops (taken or planned) | 37.07 | 1.74 | 35.04 | 2.19 |
| Ask friends/family for help (taken or planned) | 23.44 | 0.74 | 22.68 | 0.88 |
| Borrowed from friends/family to meet spending needs in previous seven days (reported) | 23.66 | 2.16 | 22.61 | 1.22 |

The price-coping question mixes actual and planned actions; the spending source item is retrospective reported behavior. These are different questions and denominators, not a follow-up verification of the intentions. Nonselected coded -99 and missing -88 distinguished for the multiple-response items; valid ordinal values 1–4 only. No direct measurement of actual transaction values, interpersonal conversation, social network edges, emotional contagion or shared interpretation. Social support is an observable reported relation to material circumstances, not evidence of intersubjective influence. Avoid identifying individual psychological states from aggregated values.

## Brazilian reflexivity: independently observed economic series

[First successful run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46575683363), feedback job 142397443681; [repeated successful run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46575875717), job 142398094937. Identical full derived JSON results confirmed across executions. All seven previous Focus and both previous Selic response digests match. New SGS 433 monthly IPCA response: HTTP 200, 96 consecutive month-start records 2018–2025, 3,564 bytes, SHA-256 21c0c7074aed38b390b915fbf142917d9cd199b4eea2cab04ff917e422eaab89. [Feedback receipt](feedback-result.json) includes all 28 quarterly observations, source URLs, hashes and direction counts.

| Q4 | Realized trailing 12m IPCA (%) | Forward 12m smoothed Focus median (%) | Selic target (%) |
|---|---:|---:|---:|
| 2019 | 4.3060 | 3.7300 | 4.50 |
| 2020 | 4.5173 | 3.5600 | 2.00 |
| 2021 | 10.0611 | 5.0746 | 9.25 |
| 2022 | 5.7848 | 5.3004 | 13.75 |
| 2023 | 4.6211 | 3.8750 | 11.75 |
| 2024 | 4.8313 | 4.9503 | 12.25 |
| 2025 | 4.2644 | 4.0152 | 15.00 |

Quarter-end Focus reference date and same-date target, compounded preceding 12 calendar months of IPCA. Monthly inflation data are final retrospective observations; not verified releases available at the reference date. These two inflation quantities are distinct horizons, not forecast errors. Of 27 quarter-to-quarter comparisons, 11 both rose, 12 both fell, two realized rose/expected fell, two realized fell/expected rose. For the 26 with a subsequent quarter: expectation increases accompanied subsequent target increase/hold/decrease 10/2/1 times; decreases accompanied decrease/hold/increase 8/4/1 times. No inferential or predictive test. A documented [BCB monetary transmission framework](https://www.bcb.gov.br/en/monetarypolicy/transmission_channels) motivates ordinary feedback through expectations, credit, spending, investment, asset prices and exchange rates. Common supply/information shocks, policy expectations, endogeneity, timing and reverse causality preclude identifying a feedback loop or its strength from the observed co-movements. The US survey is not joined to the Brazilian series; no linked population or company-level causal claim.

## Source-based intersubjectivity bridge

[Cavallo, Cruces & Perez-Truglia (2017)](https://doi.org/10.1257/mac.20150147) report survey experiments differentiating personal remembered price experience, inflation statistics and context in expectation formation. [Cleveland Fed 2024 research summary](https://www.clevelandfed.org/publications/research-in-brief/2024/rib-20240812-social-networks-and-inflation-expectations) reports network-related amplification of inflation expectations using county expectations and network connection data, not individual emotional contagion. [Coibion, Gorodnichenko & Weber (2022)](https://doi.org/10.1086/718982) report randomized communication treatments and subsequent household spending measurements. These source-reported conventional findings are not new replications in this repository. They distinguish information reception, personal appraisal, shared meanings, behavior and potential aggregate consequences; they do not establish celestial influence.

## Astrological differentiation and next development choice

Use separate Western psychological/archetypal symbolic interpretation and Vedic Lahiri graha/rashi/tithi/lordship interpretations to motivate rival hypotheses about persistence, adjustment or context sensitivity, not label anyone's state. No new ephemeris calculation or astrology fit in this inquiry: survey collection windows are broad, exact response times and consenting natal data unavailable, and prior financial partitions are spent. The portable reference distinguishes shared-sky associations, natal-response interactions, independently measured communication/support effects, and randomized belief/framing effects. All require separate measurements, appropriate ordinary controls, time-level exposure clustering, ethics/consent where appropriate, no real-money inducement and independent validation. This develops research designs rather than executing new human participant research.

Owner decision: advance **Information, Interpretation and Social Transmission** through actual public and authorized data on information shocks, differing expectations and observed interaction or action, rather than treating the current gradient as a proven collective psychological mechanism. Seek Brazil-specific, comparable survey measures and historical availability; preserve independent rival explanations and source-specific populations. No new required runtime.

## Reproduce and rights

Repository root, Python 3.11, openpyxl==3.1.5 and numpy==2.3.5 for survey; existing optional exchange-calendars==4.13.1 and pyswisseph==2.10.3.2 for reused BCB acquisition imports (no astronomical computation here).

```sh
python research/collective-subjectivity/hps_probe.py
python research/collective-subjectivity/subjectivity.py
PYTHONPATH=skills/astrofinancial-sensemaking/scripts python research/collective-subjectivity/feedback.py
```

Census source attribution and disclosure-reviewed public-use files; BCB [Focus dataset](https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado), SGS 432/433 (BCB open-data attribution). Keep raw source archives/records temporary; never redistribute microdata, record IDs or personal profiles. All previous results preserved. New evidence is descriptive, E0 symbolic hypotheses remain unvalidated, no causal or forecasting claim.
