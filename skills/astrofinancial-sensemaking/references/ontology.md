# Minimal operational ontology

| Entity | Required meaning |
|---|---|
| Observation | Value, units, timestamp, coordinate frame or instrument, provenance |
| Configuration | Computable angular relationship and convention |
| Interpretation | Tradition, school, source, claim, applicable context |
| Financial phenomenon | Instrument, price convention, outcome and period |
| Hypothesis | Exposure, outcome, horizon, population, comparator, null, registration time |
| Experiment | Frozen hypothesis, data digests, method, split, parameters, results |
| Evidence | Specific claim evaluated, uncertainty, limitations, provenance |
| Confounder | Candidate alternative explanation and control |
| Lesson | Methodological conclusion grounded in a specific experiment |

Relations: calculated_from, interpreted_by, hypothesized_to_correlate_with, conditioned_by, evaluated_against, supported_by, contradicted_by, potentially_confounded_by, replicated_in, supersedes. Never infer causation from an association.

Claim stages: E0 symbolic interpretation, E1 registered hypothesis, E2 exploratory evidence, E3 untouched prespecified validation, E4 independent replication, E5 prospective support. Retain contradicted, inconclusive and not-evaluable outcomes separately. E3+ requires evidence beyond this starter engine's exploratory output. Synthetic fixtures receive no empirical maturity label. Agreement between traditions sharing geometry is not replication.

## Human-mediated extension

| Entity | Required meaning |
|---|---|
| Human subject | Embodied person; use consented, authorized data for individual research |
| Psychological construct | Independently defined and measured affect, cognition, motivation or other latent state; not assigned by astrology |
| Behavioral observation | Observed decision/action, actor population, timing, provenance and alternatives |
| Aggregate expectation | Population, statistic, reference period, rolling response window, composition and measurement limits |
| Institution | Social organization, legal identity, governance, resources, authority and material constraints; no presumed individual psyche |
| Institutional event chart | Sourced historical event identity and uncertainty; not the natal chart of employees |
| Narrative exposure | Observed or experimentally assigned belief-related information; distinct from astronomical exposure |
| Mediation hypothesis | Specified exposure, intermediate, downstream outcome, temporal ordering, confounders, causal assumptions and identification limits |

Relations: acts_within, constrained_by, aggregated_from, measured_by, hypothesized_to_mediate, exposed_to_narrative, alternative_explanation_for. Do not infer an individual's state from an aggregate (ecological fallacy), a corporate psyche from organizational agency, or a causal mediation path from a correlation. Symbolic event interpretation remains legitimate E0 without asserting physical influence. See [human-mediated research](human-mediated.md).

## Institutional agency extension

| Entity | Required meaning |
|---|---|
| Authorized role | Acting capacity, mandate, applicable authority, decision rights and material constraints |
| Deliberative event | Participants in authorized roles, available information, alternatives, rule, timing and source |
| Recorded vote | Documented choice between alternatives by an authorized participant; not a psychological measurement |
| Institutional decision | Rule-mediated collective act, valid authority, decision date, announcement and implementation |
| Forecast target identity | Precisely defined economic quantity, horizon or meeting label, population, reference date and historical availability |
| Survey-median discrepancy | Actual outcome minus prior same-horizon survey median; distinct from traded surprise |

Relations: authorized_by, advises, votes_for, aggregated_under, decides, announces, implemented_on, represented_in_series_on, anticipates, updates_same_target. Maintain distinct clocks and measurement levels. See [agency and institutional mediation](agency-institutional-mediation.md).

## Collective subjectivity extension

| Entity | Required meaning |
|---|---|
| Experienced material constraint | Respondent's report of concrete difficulty; distinguish from externally measured resources or prices |
| Subjective appraisal | Perception, reported affect, concern or interpretation; measure and reference window must be explicit |
| Coping intention/action report | Item wording, time window, eligibility, intention versus reported past action |
| Social interaction | Observed or assigned communication/support relation, direction, timing and population |
| Collective distribution | Defined population, statistic, survey weight, missingness, reference period; not a collective mind |
| Reflexive feedback hypothesis | Temporally ordered reciprocal links between measured experience, action, conditions and subsequent experience, with alternative causes and identification limits |

Relations: experiences_constraint, appraises, reports_affect, intends, reports_action, communicates_with, receives_support, contributes_to_distribution, hypothesized_to_feed_back. Do not infer interpersonal propagation from independent cross-sections or causation from co-movement. See [collective subjectivity](collective-subjectivity.md).

## Information and interpretation extension

| Entity | Required meaning |
|---|---|
| Information event | Sourced content, origin, announcement and availability clocks, target horizon |
| Actual information exposure | Observed or assigned reception, actor population, timing, content and channel; not inferred from public availability |
| Elicited interpretation | Attributed reported appraisal or judgment, prior information and measurement context |
| Causal narrative | Actor-attributed explanatory nodes and asserted links, horizon, source and uncertainty; not a verified causal model |
| Directional transmission | Independently observed or assigned sender-receiver exchange, timing, message, common shocks and selection |
| Forecast distribution comparison | Matched target, calculation base, reference date, distribution statistic, respondent counts and composition uncertainty |

Relations: makes_available, receives, interprets_as, attributes_cause_to, communicates_to, updates_judgment, changes_composition, contributes_to_distribution. Distinguish external information from reception; differences in aggregate statistics cannot identify individual updates or interpersonal propagation. See [information and interpretation](information-interpretation.md).

## Cognitive mediation extension

| Entity | Required meaning |
|---|---|
| Prior belief | Elicited pre-exposure belief about a specified target; time, instrument, population |
| Information assignment | Assigned content, comparison, allocation procedure; distinct from actual reception and comprehension |
| Attention cue | Assigned salience intervention or independently measured attention, with distinction between the two |
| Adopted explanatory model | Independently elicited causal links; distinct from assigned narrative and verified economic mechanism |
| Target-specific expectation | Elicited expected quantity, horizon and units; distinct from confidence and distributional uncertainty |
| Confidence / uncertainty measure | Exact question, construct, scale and source transformation; confidence in understanding is not forecast precision |
| Matched belief revision | Same subject and compatible target measurements, chronology, missingness and selection |
| Narrative-dependent response | Explicit factorial contrasts and interaction estimand; distinct from identified mediated effect |
| Choice opportunity | Alternatives, incentives, eligibility, constraints, timing and observed versus hypothetical action |

Relations: assigned_information, assigned_cue, attends_to, endorses_model, expects_target, reports_confidence, revises_same_target, chooses_among, contrasts_with. Never infer uptake or latent mediation from assignment alone; do not infer persistence from selected follow-up respondents or actual action from an expectation. See [cognitive mediation](cognitive-mediation.md).

## Judgment-to-action extension

| Entity | Required meaning |
|---|---|
| Action probability | Elicited probability, specified action, eligible actor, horizon and units; distinct from intent and confidence |
| Action intention | Reported plan, alternatives and timing; not a realized event |
| Material constraint | Independently qualified resources, prices, liquidity, access, mandate, capacity or other actual restriction; distinguish perceived constraint and proxy |
| Realized action | Reported or independently observed purchase, transaction, decision implementation or behavior; source, actor/population, time, measurement and amount if available |
| Matched action observation | Same authorized panel identity, aligned prospective and retrospective action definitions, time windows, selection and missingness |
| Calibration comparison | Fixed probability bins, observed frequencies, sample coverage, scoring rule, comparison reference and evaluation status |
| Financial transmission mechanism | Independently sourced links from observed action or aggregation to issuer, institutional or financial outcomes, with rivals and identification limits |

Relations: intends_action, assigns_probability_to, has_opportunity, constrained_by, reports_realization, implements_decision, matched_with, evaluated_for_calibration, hypothesized_to_transmit_to. Do not identify an action from its expected probability, a constraint from a forecast miss, or a financial consequence from a subjective judgment alone. See [judgment and material action](judgment-action.md).

## Material reproduction and issuer transmission

| Entity | Required meaning |
|---|---|
| Material resource/constraint | Actor/population, income/asset/debt/opportunity, real/nominal, eligibility and horizon |
| Economic stock/flow | Unit, coverage, aggregation rule, reference period and non-overlap; rate denominator if known |
| Sectoral exposure | Product/service, domestic/export mix, actual quantity versus price or estimated opportunity, actor/issuer scope |
| Issuer account observation | Exact registrant, consolidation, code/caption, statement, period start/end, version, currency/scale and publication clock |
| Accounting bridge | Qualified mapping between observed action, sector quantity, issuer price/volume/mix, revenues, costs, financing and result; gaps, rivals and vintage discrepancies |
| Security outcome | Instrument-specific adjusted return convention, corporate actions, session and actual information availability, separate from company accounting performance |

Relations: constrains_opportunity, aggregates_to, exposes_sector_to, recorded_in_account, adjusted_or_restated_as, hypothesized_to_transmit_to, distinct_from_security_outcome. Neither common exposure nor issuer co-movement establishes causal mediation. See [material transmission](material-transmission.md).

## Comparative sector-conditioned extension

| Entity | Required meaning |
|---|---|
| Comparative security pair | Exact instruments, share rights, time-qualified control and sector/subsector, common sample and material confounders |
| Event-screened price observation | Adjacent sessions, raw close convention, known action/factor screen and remaining incompleteness; not total-return qualification |
| Filing availability | Exact document and version, reference period, CVM receipt date, verified announcement/session timestamp if known |
| Comparative accounting sensitivity | Alternate valid residual construction, affected current/prior vintages and retained/excluded comparison pairs |
| Explanatory comparator | Contemporaneous peer or index realization, training/evaluation windows, baseline and loss; not forecast |
| Prospective exposure support | Distinct traditions, calculated flags, fixed observation clock, calendar status, exclusive/joint cells, runs and regime concentration; no outcome evidence |

Relations: compares_with, shares_sector_exposure, differs_in_control, screened_for_known_actions, received_as_version, sensitive_to_vintage, explains_contemporaneously, requires_prior_availability, has_exclusive_support. Do not identify ownership effects, human mediation or forecasting skill from these comparisons. See [comparative sector-conditioned research](sector-conditioned.md).

## Event-conditioned extension

| Entity | Required meaning |
|---|---|
| Decision episode | Identified authority, decision, documented anticipation, announced content, approval/release/effective clocks and ordinary alternatives |
| Disclosure witness | Exact original or revised document/version, issuer, scheduled release, source delivery date, verified public timestamp if available, information content |
| Surprise candidate | Same-target actual-minus-prior expectation, pre-event availability, calculation base and guidance distinction; rate change is not surprise |
| Event-window eligibility | Fixed before/after horizon, session identity, corporate-action screen, explicit missing endpoints and matched support |
| Disclosure collision | Related or competing document/event within declared window; date-only cannot imply sequence or causal contribution |
| Reference geometry | Exact calculated reference instant/interval, distinct from actual release time, separate traditions, exposure counts and uncertainty |

Relations: anticipates, approves, announces, delivered_as_version, becomes_effective, precedes, overlaps, eligible_for_comparison, excluded_for_contamination. A market response is not an identified human-mediated or ownership mechanism; a regulatory lower time bound is not actual release. See [event-conditioned comparative transmission](event-conditioned.md).

## Expectation-revision extension

| Entity | Required meaning |
|---|---|
| Aggregate expectation snapshot | Population/calculation base, exact target/horizon, reference date, actual availability if known, median/SD/count and missingness |
| Decision discrepancy | Actual same-target level minus prior qualified forecast; separate from actual rate change and market surprise |
| Conditional communicated path | Source decision/publication, target horizon(s), conditional levels or direction, scenario dependence, eventual outcomes when known |
| Revision persistence | Fixed target, pre-reference and later snapshots, sign retention/reversion/reversal, distribution/composition limits |
| Eventual forecast error | Same fixed later observed target, paired known-outcome snapshots, retrospective qualification |
| Market-implied surprise | Exact permitted rate instrument/maturity, actual trading/announcement clocks, pre-event implied forward and post-event rate, risk and information effects; not causal shock automatically |

Relations: anticipates_target, differs_from_forecast, conditionally_guides, revises_same_target, retains_revision_sign, compares_with_eventual_target, reprices_path. Distinguish reference-date aggregate from individual receipt or belief. See [expectation and revision](expectation-revision.md).

## Market repricing extension

| Entity | Required meaning |
|---|---|
| Offered yield snapshot | Security family, maturity, annual yield unit, side, reference/availability/settlement clock and source vintage; not executed transaction |
| Same-issue repricing | Fixed security identity, matched quote dates and side, eligible comparison window |
| Constant-tenor quote estimate | Calendar tenor, same bounding issues across comparison, interpolation/gap and no extrapolation |
| Nominal / real / compensation decomposition | Same tenor and dates, annual log-gross units, arithmetic identity, risk/liquidity/indexation limits |
| Policy/information rival | Defined policy, authority outlook, shared public news, policy-rule misperception, risk premium or constraints; requires independent evidence |

Relations: quotes_security, reprices_same_issue, brackets_tenor, decomposes_compensation, competes_with_explanation. No link to identified shock or internal state merely from observed direction. See [market repricing](market-repricing.md).

## Observed allocation extension

| Entity | Meaning |
|---|---|
| Settled flow | Issuer perspective, cash event kind, source issue, family, reference/availability and amount/quantity; distinct from order |
| Contractual payment | Source-reported maturity, coupon or payout; distinct from voluntary early repurchase |
| Allocation share | Cash by family over same-side gross reported cash; no linked-person inference |
| Same-issue decomposition | Complete matched windows, effective cash per unit, quantity and price components |
| Exposure denominator | Qualified outstanding holdings and eligible choice set; separate revaluation and flows |

Relations: settles_issue, pays_contractual_cash, allocates_reported_cash, decomposes_same_issue, conditions_on_exposure. See [portfolio allocation](portfolio-allocation.md).
