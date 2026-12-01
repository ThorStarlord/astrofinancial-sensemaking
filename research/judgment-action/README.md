# Judgment, agency and material action

## Research question and boundary

The prior experimental cognitive-mediation case found that randomly assigned narratives modify responses to information. It did not observe spending or choice. The new responsibility is to distinguish an expected action, an intended action, an available opportunity, a constrained decision and actual material behavior. Select a matched public household survey because it contains the same four-month purchase categories prospectively and retrospectively, rather than extrapolate beliefs into expenditure. Actual reported purchases are closer to behavior than forecasts or hypothetical plans but are not transaction-verified expenditure.

## Source and reproducibility

- [SCE Household Spending Survey](https://www.newyorkfed.org/microeconomics/sce/household-spending), [questionnaire](https://www.newyorkfed.org/medialibrary/media/research/microeconomics/interactive/downloads/sce_household-spending-questionnaire.pdf) QSP3 (past four months), QSP4 (next four months), K2e (budget/planning), QSP15new (income variability), and [terms of use](https://www.newyorkfed.org/privacy/termsofuse). The workbook is public-use and the terms permit analysis with attribution. Retain the original workbook notice in the result. No respondent identifiers, raw records, free text or external linkage retained. No recruitment.
- [Source acquisition](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46698302511), [encoding qualification](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46698471148), [successful analysis](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46698669143), runner commit baca6c9aa9b5347191d484fa66c6a0babfadd70f. Source 9,948,596 bytes; SHA-256 28a7db5ab148914c03e5a54883f583ce628ed1ee178f188f29c2c70a0f615ad2. No fabricated or imputed records.
- [Protocol](PROTOCOL.md), [schema-specific protocol](ANALYSIS-PROTOCOL.md), [runner](study.py), [retained aggregate results](aggregate-result.json). Python 3.11 with research-only openpyxl 3.1.5. Reproduce via `python research/judgment-action/study.py` with the exact source bytes. A changed workbook must receive a newly qualified study, not overwrite the historical receipt. Source verification and calculation workflow retained in history only.
- Source: Survey of Consumer Expectations, ©2013-2020 Federal Reserve Bank of New York. The SCE data are available without charge at https://www.newyorkfed.org/microeconomics/sce and may be used subject to license terms posted there. The New York Fed disclaims any responsibility for this analysis and interpretation of Survey of Consumer Expectations data.
- Workbook attribution as retained in the receipt: Source:  Survey of Consumer Expectations, © 2013-26 Federal Reserve Bank of New York (FRBNY).   The SCE data are available without charge at www.newyorkfed.org and may be used subject to license terms posted there.  FRBNY disclaims any responsibility or legal liability for this analysis and interpretation of Survey of Consumer Expectations data.

## Executed result

33,782 source data rows, 26,053 within the 24 April/August/December waves from April 2017 through December 2024. Of 25,168 eligible origin-wave rows (exclude the last wave), 14,114 (56.08%) have an exactly four-month-later row with the same anonymous survey identifier. There are 8,702 distinct matched identifiers. Panel rotation, nonresponse and coverage/eligibility may all contribute to unmatched rows; do not call all unmatched observations attrition. No duplicate keys. Twelve all-zero past-purchase blocks in the selected waves are rejected; nine of these occur at matched follow-up. Per-category missing probabilities are separately retained and can overlap with invalid follow-up blocks. Six fixed purchase categories yield 78,745 valid probability–outcome pairs; repeated observations and correlated categories are not independent subjects.

Unweighted descriptive same-source matched-pair results; probabilities and reported occurrence percentages; Brier score lower is better. The constant comparison is the same sample category base rate, an in-sample descriptive reference, not a held-out model.

| Purchase category | Valid pairs | Mean stated probability (%) | Subsequently reported (%) | Brier | Constant reference Brier |
|---|---:|---:|---:|---:|---:|
| Appliances | 13,041 | 11.57 | 12.08 | 0.11941 | 0.10619 |
| Electronics | 13,085 | 17.90 | 21.66 | 0.18988 | 0.16968 |
| Furniture | 12,972 | 12.78 | 11.15 | 0.10786 | 0.09905 |
| Home repairs | 13,355 | 25.33 | 23.53 | 0.18468 | 0.17996 |
| Vehicles | 12,910 | 9.57 | 10.75 | 0.10352 | 0.09595 |
| Vacations | 13,382 | 30.30 | 27.64 | 0.19228 | 0.20001 |

Aggregate expectation and reported occurrence differ by -3.76 to +2.66 percentage points, but bin-level mismatch is substantial. All six categories show strictly increasing observed occurrence across the five fixed probability bins. In all six, the zero-probability bin has nonzero purchase reports, and the highest bin's mean probability substantially exceeds its observed occurrence rate. This is positive ranking information combined with poor calibration, not evidence that subjective expectation is irrelevant. Five of six category Brier scores are worse than the constant base-rate reference; vacations are the exception.

| Category | Zero-bin pairs | Zero-bin reported (%) | Highest-bin pairs | Highest-bin mean probability (%) | Highest-bin reported (%) |
|---|---:|---:|---:|---:|---:|
| Appliances | 6253 | 7.66 | 411 | 94.89 | 40.88 |
| Electronics | 4896 | 12.83 | 721 | 93.58 | 42.44 |
| Furniture | 6504 | 5.46 | 489 | 94.44 | 46.83 |
| Home repairs | 4306 | 7.71 | 1418 | 95.29 | 53.95 |
| Vehicles | 7668 | 7.21 | 348 | 94.09 | 47.41 |
| Vacations | 4958 | 8.55 | 2470 | 95.85 | 60.08 |

The highest bin is (75,100] percent, not an independently measured confidence or willingness construct. A high probability with a nonpurchase is not necessarily a mistaken individual probability forecast; calibration is a distributional property, conditional on the comparability and availability of observations. The survey windows align by reference month rather than exact response day. Retrospective reports can contain recall/measurement errors and may not refer to the identical purchase opportunity. Changes in conditions, preference and opportunity remain rival explanations.

### Material circumstances, not a causal constraint diagnosis

The retained strata use origin-wave budget/planning (K2e yes/no) and prior monthly income variability (QSP15new: less than 5%, 5–15%, more than 15%). For example, reported home repair rates are 24.66% among budget planners and 21.54% among nonplanners; mean stated probabilities are 25.68% and 24.73%, respectively. For vehicles, reported purchase rates are 10.45%, 12.23% and 11.28% across the three income-variability groups. These descriptive group differences neither isolate a constraint nor estimate a budget intervention effect. No causal adjustment, survey weighting, independent evaluation, statistical inference, financial advice or celestial fit. Missing small strata have counts only. The observation that one group forecasts less accurately than another is not a statement about inherent cognitive ability.

All six category totals were reconciled against bins, origin-wave counts and both separate strata; every unsuppressed exhaustive group mean, outcome rate and Brier was independently recomputed with count weighting, plus six constant base-rate Brier identities (66 checks). The analysis includes all six categories and every nominally adjacent origin period, not selected striking examples.

## Conventional evidence comparison

- [Coibion, Georgarakos, Gorodnichenko and van Rooij (2023), How Does Consumption Respond to News about Inflation?](https://doi.org/10.1257/mac.20200445): randomized information in Dutch households; authors report higher durable spending with reduced inflation expectations but imprecise nondurable effects. Perceived real-income and aggregate-spending expectations are a proposed explanation. The authors find little role for measured cognitive/financial constraints in explaining responses in this particular study. The indexed replication archive was not independently acquired or analyzed here.
- [Ueda (2024), Inflation Expectations and Spending: Evidence from an Experiment and Bank Transaction Data in Japan](https://kozoueda.w.waseda.jp/Mizuho_survey2_20240826.pdf): source-reported randomized experiment with about 2,500 bank-account holders; expectation changes did not translate to a detectable spending response. The study uses bank data under a strict contract, not publicly authorized input for this repository.
- [Schnorpfeil, Weber and Hackethal (2023), Households' Response to the Wealth Effects of Inflation](https://doi.org/10.3386/w31672): source-reported information experiment and administrative bank records; knowledge of nominal-debt erosion altered real-wealth beliefs and actual consumption. Hypothetical debt choices are not observed debt issuance.
- [Jiang, Kamdar, Lu and Puzzello (2026), How Do Households Respond to Expected Inflation?](https://doi.org/10.1093/jeea/jvag050): hypothetical higher-inflation scenarios; most respondents report no spending-plan change; fixed budgets and perceived irrelevance are cited, and decreases dominate among revisers. [CC BY 4.0 replication archive](https://doi.org/10.5281/zenodo.21210596) is identified, not analyzed here. This is evidence about elicited plans and stated reasons, not actual purchases.

These are external authors' findings, not repository replications. The SCE inquiry does not measure randomized inflation information, inflation expectations or exogenous budget changes; it studies purchase probability versus later reported occurrence, not inflation-to-consumption causal pass-through. Do not pool these heterogeneous estimands.

## Reconciliation and next responsibility

The [portable judgment-to-action method](../../skills/astrofinancial-sensemaking/references/judgment-action.md) makes expectation, intention, probability calibration, opportunity, material constraint, actual action and downstream institutional consequence distinct. This supports a human-mediated inquiry architecture, not astrology. Prior conventional and astrological results remain intact.

Next: investigate independently measured material responses to a documented economic shock or decision opportunity, connecting observed behavior to issuer/sector revenue, credit, balance sheets or market exposure through ordinary economic mechanisms. Prefer a Brazilian public, source-qualified series or linked aggregate institutional records for contextual relevance; do not pretend household evidence transfers quantitatively to BBAS3/PETR4. If a causal or participant-level link is unavailable, retain the strongest bounded empirical statement. Astrological hypotheses require a separate qualified exposure and prospective/independent evaluation, not a fit on the spent SCE panel.
