# Longitudinal human judgment and behavioral adaptation

As of 2026-12-07. Resume the real-data blocker in [subjective judgment and material action](../subjective-judgment-action/README.md), base b93f1102e84d98b8d08bf12e54798ab84ae97e78. **Executed real linked household-survey reanalysis, retrospective temporal calibration, successive-horizon discrimination, financial-circumstance comparison, and adversarial shrinkage controls.** No new participants, verified purchase transactions, causal learning estimate, astrological exposure, prospective forecast qualification or recommendation. The prior method is exercised; no new Skill or mandatory workflow.

## 1. Acquisition and actual linked observations

Direct local download again failed DNS; an earlier acquisition run retained no workbook artifact. Reused the repository's hosted public-data research route with an isolated one-job workflow and excluded the standard foundation push validation on the temporary research branch. [Original analysis run 47803182512](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47803182512), job 146574252753, executed commit 53a5bbca1e4c3a485d15391fe5b03a66aa6fa7f0. [Circumstances run 47803471027](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47803471027), job 146575220713, commit be51a6bc07c2f994e18ee2ee910b621351d74e6b. [Control run 47803724236](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/47803724236), job 146576094126, commit 17932c9252de7cf80b9c21f226144f82c8107eaa. All three actual hosted jobs succeeded with Python 3.11/openpyxl 3.1.5. All recovered the exact prior 9,948,596-byte workbook, SHA-256 28a7db5ab148914c03e5a54883f583ce628ed1ee178f188f29c2c70a0f615ad2. Reuse the prior loader's hash, source/schema, panel-key and coverage checks. No workbook or individual records committed or printed; the final PR tree restores the original foundation workflow and contains no temporary research workflow. The temporary workflow and exclusions are visible only in execution history.

Source: [SCE Household Spending Survey](https://www.newyorkfed.org/microeconomics/sce/household-spending), [questionnaire](https://www.newyorkfed.org/medialibrary/media/research/microeconomics/interactive/downloads/sce_household-spending-questionnaire.pdf), [terms](https://www.newyorkfed.org/privacy/termsofuse), [FAQ](https://www.newyorkfed.org/microeconomics/sce/sce-faq). Source: Survey of Consumer Expectations, © 2013-26 Federal Reserve Bank of New York (FRBNY). The SCE data are available without charge at www.newyorkfed.org and may be used subject to license terms posted there. FRBNY disclaims any responsibility or legal liability for this analysis and interpretation of Survey of Consumer Expectations data. Exact workbook notice and attribution retained in each result.

| Coverage | Observations |
|---|---:|
| Selected source waves, Apr 2017–Dec 2024 | 24 |
| Eligible two-wave origins | 25,168 |
| Matched two-wave origins | 14,114 |
| Eligible three-wave origins | 24,199 |
| Matched three-wave origins | 5,412 |
| Complete category-level two-wave pairs | 78,745 |
| Complete category-level three-wave chains | 28,529 |
| Evaluation two-wave pairs | 46,158 |
| Evaluation second-horizon chains | 17,868 |

Only 22.36% of eligible three-wave origins have both later wave records. Panel rotation, selection, eligibility and response contribute; not all unmatched observations are attrition. These are matched respondent-origin chains (not unique people); six categories per household and overlapping chains are dependent. Household purchases may be made by someone other than the responding person. QSP4 is a probability for a purchase in the *next* four months, QSP3 a retrospective report over the past four months. Match reference months, not actual interview or transaction dates. A and B forecast different horizons, not the same outcome. Reported purchase occurrence is not verified expenditure, value, desire, intention, affect, or actual decision under a specified constraint. Preserve incomplete cases and never treat absent reports as negative outcomes.

## 2. Historical calibration rather than opposing judgment to data

[Protocol](PROTOCOL.md) frozen before the new linked results; prior aggregate outcomes already known, not independent confirmation. For each origin Apr 2020–Aug 2024, use only earlier origins at least 28 months earlier (four-month follow-up plus nominal eighteen-month microdata lag plus six-month buffer; publication dates and original vintages not authenticated). Use five fixed probability bins (0, (0,25], (25,50], (50,75], (75,100] percent) and fixed 50 pseudo-observations at the historical base rate, no optimized hyperparameters. Compare on identical complete observations. The constant loss q²+y(1−2q) and source witness agree with the previous aggregate analysis.

| Category | Evaluation n | Raw Brier | Historical base-rate Brier | Historical bin calibration Brier | Reduction vs base |
|---|---:|---:|---:|---:|---:|
| appliances | 7614 | 0.123734 | 0.113014 | 0.107712 | 4.69% |
| electronics | 7658 | 0.189269 | 0.169512 | 0.161430 | 4.77% |
| furniture | 7552 | 0.110921 | 0.101892 | 0.093877 | 7.87% |
| home_repairs | 7907 | 0.186179 | 0.185934 | 0.162219 | 12.75% |
| vacations | 7931 | 0.188945 | 0.200954 | 0.161525 | 19.62% |
| vehicles | 7496 | 0.101998 | 0.095249 | 0.089414 | 6.13% |

All six categories have lower pooled forecast error after calibration than both raw probabilities and the historical category base rate. This is an actual retrospective demonstration of the earlier resolution/calibration possibility, not just an in-sample bin oracle. It is not a certified operational forecast: the data release proxy, conditional complete-pair population, changing opportunities, repeated subjects and known prior outcomes limit the inference. No causal learning, significance or general-population weighting. Do not train a calibration on future outcomes, assume a universal individual psychological trait, or use these scores as stock signals.

## 3. Successive horizons: previous behavior and newer judgments

At A respondent states p for horizon A–B, B reports y and states q for horizon B–C, C reports z. In the complete chains (p,y,q,z), compare actual second occurrence across first occurrence, and changes q−p. All six categories and all supported initial-probability strata retained.

| Category | Complete chains | Second purchase % given no first purchase | Second purchase % given first purchase | Mean q−p, no first purchase (pp) | Mean q−p, first purchase (pp) |
|---|---:|---:|---:|---:|---:|
| appliances | 4707 | 9.07 | 31.68 | 0.48 | -4.57 |
| electronics | 4720 | 16.89 | 39.28 | -0.46 | -4.23 |
| furniture | 4677 | 8.47 | 31.71 | 0.24 | -4.20 |
| home_repairs | 4884 | 15.85 | 46.43 | -1.73 | 0.74 |
| vacations | 4908 | 16.02 | 52.82 | -0.09 | -2.37 |
| vehicles | 4633 | 8.88 | 25.61 | 1.08 | -10.72 |

First purchase reports are associated with much higher subsequent purchase frequencies in all categories. In five categories mean subsequent probability falls among those who made a prior purchase; home repair is the exception. Both can coexist because initial subjective probability is itself selected, opportunity/need can change, and persistent household circumstances can increase recurrence. Conditioning by initial probability sharpens the interpretation: among initial probabilities ≤25%, q increases more following a reported purchase than following no purchase in all six categories. Among initial probabilities >75%, q declines in both first-outcome strata for all six. For vehicles, initial high-probability respondents with a first purchase (n=58) move from 95.17% to 13.02%, with 20.69% second occurrence; those without first purchase (n=58) move 93.28% to 31.14%, with 17.24% second occurrence. These different horizons and purchase opportunities, selection by p, mean reversion, recurring needs and durable replacement all compete with a learning interpretation. Do not label people irrational or infer a causal effect of buying. No same-target belief revisions observed.

The second-horizon comparison uses the same 28-month gap between second origins and the same fixed prior count 50. Historical category base, historical first-purchase conditional rate, current-probability bin rate, and joint first-purchase/current-bin rate (shrunk to first-purchase conditional rate). Compare against raw q and carry-forward p on the same second outcome. The carry-forward comparator is deliberately naive since the first probability concerns a different opportunity.

| Category | Evaluation n | Carry p | Raw q | Base | First purchase | Current bin | Joint |
|---|---:|---:|---:|---:|---:|---:|---:|
| appliances | 2932 | 0.130358 | 0.121720 | 0.112395 | 0.106709 | 0.108553 | 0.104317 |
| electronics | 2945 | 0.193162 | 0.186357 | 0.169837 | 0.160955 | 0.161681 | 0.155706 |
| furniture | 2907 | 0.119297 | 0.111023 | 0.100409 | 0.095683 | 0.093672 | 0.091707 |
| home_repairs | 3098 | 0.199489 | 0.179754 | 0.183423 | 0.166981 | 0.160136 | 0.155936 |
| vacations | 3118 | 0.227853 | 0.181725 | 0.197982 | 0.168497 | 0.157662 | 0.149045 |
| vehicles | 2868 | 0.113727 | 0.093423 | 0.091924 | 0.089628 | 0.086294 | 0.085436 |

Newer raw q beats carry p in all categories, from 3.52% (electronics) to 20.24% (vacations) relative Brier reduction. Joint beats the historical category baseline in every category, by 7.06–24.72%, and beats both first-purchase and current-bin-only comparators. This is evidence of complementarity among these tested predictive arrangements, not proof of the causal contribution of each component or independent out-of-sample qualification. As the next section demonstrates, additional shrinkage itself can improve a forecast, so avoid overclaiming the mechanism of the joint improvement. Train and score retrospectively on complete triples; no true as-known sample certification.

## 4. Financial circumstances and the necessary adversarial control

Original three-level partitions of K2e budgeting/planning and QSP15new reported income variability were suppressed because of nonempty small missing-data cells. Do not reconstruct them by subtraction. [Amendment](AMENDMENT.md) specified a binary documented-change indicator (both observed codes differ) versus all other records, including missing. This is not a stable-state comparison, and the indicator neither measures income level/change, verified affordability, nor a binding constraint. Changes may be responses to prior events, and direction is not identified by a binary change flag. Both documented-change groupings produced usable aggregate partitions; [circumstances result](circumstances-result.json) preserves all six category results. Income-variability documented-change groups have positive q−p in five categories, negative for electronics; the comparison group has negative q−p in all six. This is a descriptive grouping of different people and circumstances, not a causal constraint effect.

Both flags, added separately as further outcome-rate splits to the joint model with another 50-observation prior, initially reduce pooled Brier versus the joint model in all six categories (roughly 0.30–1.12%). But this changes the effective estimation as well as the information. [Control amendment](CONTROL-AMENDMENT.md) was added after the first circumstances results. Re-estimate the entire original joint cell using its previous prediction as the same 50-count prior (unsplit); and keep each flag subgroup's historical count and prior but replace its observed outcome mean with the parent-cell mean (matched shrinkage). The latter control excludes subgroup-specific outcome information but still allows flag-dependent sample sizes and shrinkage. This comparison tests a concrete alternative explanation for the apparent gain, not a causal model.

| Category | Original joint | Budget split | Budget matched control | Income split | Income matched control | Unsplit re-estimation |
|---|---:|---:|---:|---:|---:|---:|
| appliances | 0.104317 | 0.103993 | 0.103694 | 0.104002 | 0.103741 | 0.103520 |
| electronics | 0.155706 | 0.155171 | 0.155248 | 0.154990 | 0.155125 | 0.155095 |
| furniture | 0.091707 | 0.091125 | 0.091141 | 0.091383 | 0.091204 | 0.091080 |
| home_repairs | 0.155936 | 0.155078 | 0.154741 | 0.154753 | 0.154521 | 0.154569 |
| vacations | 0.149045 | 0.147380 | 0.147435 | 0.148008 | 0.147627 | 0.147317 |
| vehicles | 0.085436 | 0.084722 | 0.084655 | 0.084781 | 0.084636 | 0.084391 |

Budget split beats the matched control in 3/6 categories (electronics, furniture, vacations), and the unsplit re-estimation in 0/6. Income split beats the matched control and unsplit re-estimation in only electronics (1/6). In electronics the raw difference versus unsplit is only about 0.000104 Brier. The unsplit re-estimation beats the original joint across all six without additional circumstance-specific outcomes. **Do not attribute the initial small gains to newly measured circumstances.** The result does not prove that financial constraints are unimportant; these proxies, sample, time definition and exploratory specification do not establish dependable incremental information. Retain negative outcomes, no tuning or post-hoc subgroup promotion. A richer model is not automatically more capable than simpler re-estimation.

## 5. Material outcome versus the cost of adaptation

An independent published conventional comparison, [Hacıoğlu Hoke, Feler, Mitchell & Chylak, FEDS Notes, Apr 24 2025](https://doi.org/10.17016/2380-7172.3767), links 2024 survey responses (9,218 panelists) and a reweighted subset of 1,566 with historical verified retail purchases since 2019. It reports that real retail spending can remain strong despite pessimistic sentiment, and that reported additional effort to cut expenses, change shopping behavior or work longer is associated with worse sentiment. The source's scope largely excludes services and housing; sentiment is retrospective self-report, not a direct clinical affect measure or causal cost estimate. The underlying proprietary data were not obtained or reanalysed. This case motivates the distinction between realized material outcome, adaptive action and effort, opportunity costs and subjective experience. An unchanged or improved material outcome may coexist with costly adaptation. Do not join its subjects to SCE or transfer its effect sizes to Brazilian borrowers/traders.

The previous [human-mediated banking case](../human-mediated-thematic-realization/README.md), [belief formation](../belief-formation/README.md) and [collective subjectivity](../collective-subjectivity/README.md) remain separate source populations and estimands. The new SCE study observes successive probabilities, reported behavior and coarse circumstance proxies in the same survey respondents; it still does not observe full subjective experience, interpretation, social influence, verified purchases, or a causal mediation chain. Use the new knowledge to design a better observation question rather than retrofit an affect explanation to the scores.

## 6. Independent Western and Vedic hypotheses: what is warranted next

The intended human-mediated astrology question is not evaluable from the retained reference waves and household outcomes alone. The source lacks qualified exact response clocks and consented natal exposure; every person in a reference wave would share a representative sky that may not match their interview or opportunity window. Many category/household observations do not create independent sky exposures. The real-data success does not license an artificial fit. No new ephemeris calculation, celestial classification or model.

Western: retain the separately attributed Mercury judgment/communication and Saturn obligation/persistence question. Specify prospectively whether a qualified degree-based exposure would relate to calibration residual or adaptive judgment conditional on measured changes in opportunity and prior behavior, not signed market returns. Vedic: retain the independent Budha discernment, Chandra circumstances/experience and Shani obligation question using its own time-qualified rashi/Drishti conventions; define a distinct measurable outcome and eligible observation times, not a Western equivalent or assumed individual Dasha. These are E0 symbolic hypotheses, not financial explanations or evidence of incremental effect.

The next research, if qualified inputs exist, should use measured experience and actual/verified behavior alongside fixed-target judgment revisions or a documented change in available choices; maintain ordinary historical calibration and previous-behavior baselines with matched regularization controls. If a celestial question is pursued, predeclare exposures, timing, ordinary drivers, time-level independence and genuinely reserved validation, and distinguish framing intervention from astrology. Do not simply add more variables to the spent SCE sample. No participant recruitment, data linkage beyond authorized survey IDs or transaction recommendations.

## 7. Reproduction, checks and disposition

Run from repository root with Python 3.11/openpyxl 3.1.5 and network access to the previously qualified workbook:
- python research/longitudinal-behavioral-adaptation/analyze.py
- python research/longitudinal-behavioral-adaptation/circumstances.py
- python research/longitudinal-behavioral-adaptation/controls.py

Each also has --self-test, exercised locally and on the actual hosted job. All scripts' Git blobs matched the locally syntax-checked versions; their executed commits are named above. [Adaptation result](adaptation-result.json), [circumstances result](circumstances-result.json), and [control result](control-result.json) are verbatim parsed aggregate outputs from the respective job logs, with provenance in [execution-receipt.json](execution-receipt.json). No derived cells manually transcribed into the witness. Connector-side 265 arithmetic/identity checks on returned aggregates: three source/coverage reconciliation, previous raw/base scores/counts to nine-decimal witness tolerance, weighted partition counts and moments, second-run and third-run joint/split scores and evaluation counts, total coverage, control conclusion. This is independent arithmetic over the returned summaries, not independent recomputation from microdata or independent replication. Full repository CI and package qualification not performed or claimed; isolated acquisition/calculation jobs succeeded. GitHub runner issued a deprecation warning for action runtime versions, not a research failure.

Same-context Development Strategy Review: retain real linked results, actual chronological calibration, recurrence and better tested joint arrangements; explicitly correct the apparent circumstance improvement using shrinkage controls. The published retail comparison supports a richer interpretation of adaptation costs without identifying a common subject-level mechanism. No new evidence of causal learning, affect-to-action, astrological mediation or operational forecasting. The original real-data blocker is resolved, the bounded longitudinal inquiry executed, and the broader human-mediated celestial question remains not evaluable without different measurements. No further framework or protected merge/release warranted. 
