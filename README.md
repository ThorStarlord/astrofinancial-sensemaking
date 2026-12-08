# Astrofinancial Sensemaking — Research-driven skill 0.5.21

A tool-enhanced Agent Skill for independent research combining Western and Vedic astrological interpretation, conventional financial research, and exploratory empirical investigation. Astrology is not established as a reliable forecasting mechanism. The aim is to evaluate hypotheses, not execute trades or promise an edge.

## Use the skill

Install or load `skills/astrofinancial-sensemaking/` in an Agent Skills-compatible host. Ask for an integrated market review, historical reconstruction, or explicit hypothesis test. The skill uses available data and tools, with bundled source-linked methods and optional upstream composition. Qualitative research does not require a backtest. See [composition](skills/astrofinancial-sensemaking/references/composition.md) and [examples](skills/astrofinancial-sensemaking/references/examples.md). Native hosted installation remains unverified.

Optional standard-library route planning for repeatable handoffs only (not necessary for ordinary research; no NumPy or network):

```sh
python skills/astrofinancial-sensemaking/scripts/compose.py plan --request skills/astrofinancial-sensemaking/assets/composition-request.json --output plan.json
```

## Run offline

Python 3.11+ and NumPy are needed for numerical studies; no keys, paid data or network are needed for the synthetic demo. From the repository root:

```sh
python skills/astrofinancial-sensemaking/scripts/run_research.py demo --output demo.json
python -m unittest discover -s tests -v
```

For local packaging: `python -m pip install .` (when build dependencies are available), then `astrofinancial demo --output demo.json`. The skill directory is directly usable in compatible Agent Skills hosts. A standalone `skill.zip` is supplied separately. Optional Skyfield requires local BSP data and a qualified dependency environment. See [skill instructions](skills/astrofinancial-sensemaking/SKILL.md) and [research protocol](skills/astrofinancial-sensemaking/references/research.md).

## Status

- Selected, licensed Hermetic Alpha and Aryaminus source components integrated; the expanded [registry](upstream/registry.json) distinguishes source-only references from observed external execution. Whole upstream runtimes are not qualified.
- Ten-model single-instrument lunar research, multi-horizon descriptive event summaries, optional release-time controls, calendar normalization and supplied-position geometry. No third-party market dataset or ephemeris kernel bundled.
- Positive and null synthetic controls and a replay of the same historical GOOG probe. No real-market predictive advantage established. Approximate Aryaminus phase timing was compared with retained USNO observations, not general JPL/Skyfield accuracy.
- See [skill-first qualification](docs/skill-first-qualification.md), [v0.2 qualification](docs/workspace-qualification.md), [v0.1 receipt](docs/foundation-qualification.md), [workspace protocol](skills/astrofinancial-sensemaking/references/workspace-protocol.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

## Additional CLI commands

```sh
python skills/astrofinancial-sensemaking/scripts/run_research.py demo --scenario positive --output demo.json
python skills/astrofinancial-sensemaking/scripts/run_research.py qualify-lunar --reference research/evidence/lunar-reference-comparison.json --output lunar.json
```

Use `normalize-market` and `geometry` for local inputs; see workspace protocol. For calendars, install the optional `calendars` extra when permitted.

## Canonical development

This repository is the canonical source. Read [canonical repository setup](docs/canonical-repository.md), [agent operating instructions](AGENTS.md), and [research inquiry portfolio](research/pilot-program.md) as useful orientation. Start with real research and let observed limitations guide improvements. Preserve the initial [BBAS3/PETR4 pilot](research/2026-11-30-bbas3-petr4-pilot.md) as a historical discovery record, not a new test or validation.

Build the portable skill from tracked files (no network or dependencies needed):

```sh
python tools/package_skill.py --output dist/skill.zip
```

The archive includes the single skill directory and license notices, not repository research records, local environments or credentials. Native host loading, upstream invocation and financial predictive validity remain separate qualification targets.

The [corporate-axis feasibility audit](research/corporate-axis-v1/README.md) and [supplementary comparative interpretation](research/corporate-anchor-inquiry/README.md) inform comparative issuer reasoning to the skill: alternative dated corporate events, date-only uncertainty, independent Western/Vedic interpretations and financial alternatives. No historical market fit or predictive advantage is claimed.

The [institutional transmission inquiry](research/institutional-transmission/README.md) adds historical cross-sector case reconstruction, source-linked classical-ruler and directed Vedic relationship methods, and a practical data acquisition handoff. These are retrospective qualitative comparisons, not evidence of a predictive effect.

[Upstream capability recovery](research/upstream-recovery/README.md) records actual hosted Astronomy Engine, Hermetic Alpha and Brasa probes, a local retained-reference Moshier replay and a PyJHora source-rule comparison. The optional tropical snapshot script delegates to an exact reviewed Astronomy Engine module; no new calculation engine or required dependency. The private Brasa export alignment route is ready for permitted reviewed market data, but the original adjusted-equity study and fresh-agent evaluation are not yet complete.

[Real reference-rate research](research/bcb-reference-rate/RESULTS.md) and the concurrent [index-only comparison](research/ibov-fixed-axis-control/README.md) exercised official BCB and Ipeadata acquisition paths. Neither demonstrated meaningful incremental loss reduction from fixed-sign features. Preserve the original issuer-specific study; the required adjusted equity histories are still missing. The portable skill now records both executed data routes and their limitations.

[Adjusted-equity input recovery](research/equity-input-recovery/README.md) exercised the authorized anonymous PETR4 sandbox: full date coverage and arithmetic, but all ten observed cash factor transitions occur one session after event flags. The concurrent [BovDB archive audit](research/equity-provider-qualification/README.md) established insufficient coverage. The original frozen two-stock study remains blocked by authenticated BBAS3 and unresolved adjustment semantics; do not treat either dataset as qualified.

The [bounded independent instruction comparison](research/beneficiary-comparison-v1/REVIEW.md) records actual small-model outputs, their failures, and the limited evaluation boundary. No general beneficiary advantage or native-host qualification is claimed.

## Corporate natal atlas

The [Corporate Natal Harmonics and Transit Resonance atlas](research/corporate-natal-resonance/README.md) contains an executed date-uncertainty calculation for all 74 issuers in the September–December 2026 Ibovespa portfolio (76 securities), including [readable company-by-company charts](research/corporate-natal-resonance/issuer-atlas.md), declared security-date candidates, alternative legal anchors and outcome-blind joint-transit activation. Use the [portable method](skills/astrofinancial-sensemaking/references/natal-resonance.md) for source-qualified chart interpretation. This is geometrical and symbolic evidence, not an established financial forecasting advantage or a historical constituent panel. CVM-derived database material has separate ODbL attribution and terms in the atlas.


## Integrated research realization (v0.5.0)

The [Petrobras, gold and global-equity inquiry](research/integrated-realization/README.md) applies dated financial sources, separate Western and Lahiri methods, calculated 90-day sky observations and natal-anchor sensitivity. The [prospective observation record](research/integrated-realization/prospective-observations.md) is a descriptive forward follow-up, not a confirmatory test. The new [integrated prospective reference](skills/astrofinancial-sensemaking/references/integrated-prospective.md) distinguishes astronomical, market-session and economic-event clocks, repeated passes from independent trials, and conditional financial mechanisms. No equity panel or predictive fit was substituted. The empirical-only small-model comparison completed; its [observed review](research/beneficiary-comparison-v1/REVIEW.md) retains both outputs and limitations rather than claiming skill advantage.

The [comparative resonance extension](research/comparative-resonance/README.md) qualifies a wider CVM-derived candidate inventory, retains 454 newly calculated event-date charts, and executes institutional/sector synastry and 2016–2025 multi-planet reference-time geometry. Use the [ticker index](research/comparative-resonance/ticker-index.md) and `python research/comparative-resonance/lookup.py TICKER` for candidate-chart lookup. This is not a verified all-B3 active roster, and the longitudinal results contain no price outcomes.


## Contextual hypothesis construction (v0.5.1)

The [executed contextual inquiry](research/contextual-hypotheses/RESULTS.md) reuses the 2,483-date comparative geometry and four actual official BCB policy/FX requests. Banking Moon-exclusive exposure remains distinguishable across policy contexts; oil FX extremes and same-edge fast/slow overlays expose important support limitations. The [portable contextual method](skills/astrofinancial-sensemaking/references/contextual-hypotheses.md) constructs rival outcomes, separates economic mechanisms and context, and counts regime episodes before market fitting. No equity return model, new financial validation or predictive result; original protocols unchanged.

## Human-mediated research (v0.5.2)

The [human-mediated method](skills/astrofinancial-sensemaking/references/human-mediated.md) prioritizes embodied human subjects, observable decisions, aggregate expectations and institutional constraints for psychological questions, without assuming a corporate psyche or established celestial influence. The [research inquiry](research/human-mediated/README.md) separates a bounded Focus aggregate-expectations study from the [reconciliation of previously documented corporate decisions](research/human-mediated/CASE-RECONCILIATION.md). Corporate event atlases, rival interpretations and frozen financial protocols remain intact. No new required runtime, individual profiling, or causal mediation claim.

## Behavioral and financial transmission (v0.5.3)

The [executed cohort/FX inquiry](research/human-mediated-transmission/README.md) uses 365 weekly CFTC Brazilian-real futures observations and exactly reproduced BCB sources to study role-based exposure changes and two conventional financial links. All four prespecified comparisons failed the incremental improvement screen. [Behavioral-transmission guidance](skills/astrofinancial-sensemaking/references/behavioral-transmission.md) separates aggregation, clearing constraints, role heterogeneity, institutional mechanisms and actual psychological measures. [Competing mechanism designs](research/human-mediated-transmission/MECHANISM-DESIGNS.md) retain distinct research routes without participant recruitment, causal claims or additional astrological fitting on spent samples.

## Subjectivity, agency and institutional mediation (v0.5.4)

The [executed institutional inquiry](research/agency-institutional-mediation/README.md) reconciles all 56 Copom meetings in 2019–2025 with official daily policy targets and 9,113 meeting-specific Focus forecast records. Forty-eight decisions match the preceding survey median; eight differ. The same next-meeting forecast horizon is followed across the event, with explicit decision/effective/reference-time distinctions. Two documented 5–4 votes illustrate why institutional action does not measure individual subjectivity. Independent Western and Lahiri event-reference calculations remain symbolic, not explanations of votes or market outcomes. The [portable agency method](skills/astrofinancial-sensemaking/references/agency-institutional-mediation.md) adds authority, deliberation, material conditions, expectation updating and issuer transmission to the prior human-mediated approach. No fit, participant profiling or causal claim.

## Collective subjectivity and intersubjectivity (v0.5.5)

The [executed subjectivity inquiry](research/collective-subjectivity/README.md) uses 147,825 public-use records across two US Household Pulse Survey collections, including 114,367 valid joint responses and all 80 replicate weights per collection. It differentiates experienced expense difficulty, reported price stress, future concern, coping actions or intentions, and actual reported family/friend borrowing. A separate 28-quarter BCB inquiry retains realized inflation, forward expectations and policy observations, with an identical repeated calculation. These descriptive observations motivate the [portable collective-subjectivity method](skills/astrofinancial-sensemaking/references/collective-subjectivity.md), not causal feedback, emotional contagion, astrological influence or transfer of US household results to Brazilian securities. No row-level data, participant profiles, new astrology fit or required runtime.

## Information, interpretation and social transmission (v0.5.6)

The [information-interpretation inquiry](research/information-interpretation/README.md) executes a matched two-base Focus comparison across 1,760 reference dates and 56 Copom meetings; a separate existing next-meeting forecast re-tabulation shows how a stable median can conceal distribution changes. The [portable method](skills/astrofinancial-sensemaking/references/information-interpretation.md) distinguishes actual exposure, interpretation, causal narrative, interaction and collective response, with source-based experimental research bridges. Aggregate forecasts do not measure individual belief updates or transmission; no new astrology fit or causal claim.


## Fixed-horizon information updating (v0.5.7)

The complementary [2026 IPCA release inquiry](research/information-transmission/README.md) uses 1,876 BCB monthly forecast records across all ten January–October reference months and separate FX observations. It distinguishes same-target discrepancies, different fixed forecast horizons, dispersion, respondent counts and correction-related releases. The existing information-interpretation method now incorporates these results alongside the earlier Copom calculation-base inquiry. No social or astrological effect identified; no new required runtime.

## Belief formation and cognitive mediation (v0.5.8)

The [experimental belief-formation inquiry](research/belief-formation/README.md) independently reanalyzes public, licensed processed experimental data from Andre et al., *Narratives about the Macroeconomy*. All 977 factorial records have assigned treatment and both outcomes. The high-minus-low spending-information contrast for inflation expectations is 1.82 pp under the spending narrative versus 0.28 pp under the energy narrative; their difference is 1.54 pp (approximate 95% interval 0.77–2.31). These unadjusted estimates are not independent replication. The [portable cognitive-mediation method](skills/astrofinancial-sensemaking/references/cognitive-mediation.md) distinguishes information acceptance, causal interpretation, attention, confidence, revision, and action. No astrological effect, causal mediation path, individual profiling, new runtime or transfer to Brazilian markets is established.

## Judgment, agency and material action (v0.5.9)

The [matched judgment-to-action inquiry](research/judgment-action/README.md) compares four-month purchase probabilities and subsequent reported purchases in 14,114 matched New York Fed SCE panel pairs, yielding 78,745 valid category observations. Higher probability bins rank later reported behavior, but strong calibration differences persist and five of six category Brier scores exceed the same-sample constant reference. The [portable method](skills/astrofinancial-sensemaking/references/judgment-action.md) separates intention, opportunity, resource constraints, actual action and downstream financial consequences. This is observational survey evidence, not transaction verification or an astrology/causal mediation test; no new required runtime.

## Material reproduction and issuer transmission (v0.5.10)

The [executed material-transmission inquiry](research/material-transmission/README.md) reconciles 28 quarters of Brazilian macro/sector and Petrobras observations, 16 selected Banco do Brasil DRE quarters, 14 actual CVM archives, public fuel volumes, income/debt and price context. It retains all eight descriptive comparisons, sensitivity to shocks/accounting regimes, actual issuer evidence, exact offline replay and gaps. The [portable material-transmission method](skills/astrofinancial-sensemaking/references/material-transmission.md) distinguishes actor, stock/flow, material opportunity, industry exposure, account/vintage and security-return translation. Separate Western and Vedic future symbolic questions remain untested; no causal chain, prediction, trade or new required runtime.

## Comparative sector-conditioned research (v0.5.11)

The [executed comparative inquiry](research/sector-conditioned/README.md) uses all four issuer identities, 64 actual consolidated issuer-quarters, 67 CVM filing versions and 283 jointly screened historical price comparisons (2022–23), with actual IBOV and chronological contemporaneous explanatory baselines. The [portable method](skills/astrofinancial-sensemaking/references/sector-conditioned.md) distinguishes issuer/sector/ownership and share rights, adjusted vs event-screened price, vintage vs publication clocks, and prior-available vs contemporaneous controls. A distinct 2027 outcome-blind geometry study measures 77 Western, 58 Vedic and only 11 joint exposures over 249 candidate dates. Preserve earlier frozen studies; no qualified total-return, causal ownership or astrofinancial validation, no new required runtime.

## Event-conditioned financial transmission (v0.5.12)

The [executed event inquiry](research/event-conditioned/README.md) reconstructs 16 Copom and two Petrobras pricing episodes, 2,222 official IPE records, staggered production/financial reports, original dated issuer statements, 283 jointly screened historical price comparisons and a separate sector-pair/index sensitivity. It documents anticipation, disclosure collisions, original-vintage and timestamp limits, severe banking coverage loss and independent reference geometry. The [portable event-conditioned method](skills/astrofinancial-sensemaking/references/event-conditioned.md) distinguishes decision/announcement/implementation, surprise and release availability, support and sample sensitivity. No qualified total-return, causal or astrological outcome validation; no new runtime dependency.

## Expectation, surprise and belief revision (v0.5.13)

The [executed inquiry](research/expectation-revision/README.md) extends 56 previously studied meetings to all 63 completed 2019–November 2026 decisions, comparing two meeting-specific Focus calculation bases (17,673 source records, 45 matched meetings), fixed next-target a1/a5/a10 updates, eventual known target error, conditional forward guidance, independent Ibovespa/FX context and seven reference-geometry snapshots. The [portable method](skills/astrofinancial-sensemaking/references/expectation-revision.md) distinguishes rate change, survey discrepancy, conditional guidance, market repricing and identified shock. No market-implied surprise data acquired, no predictive/causal fit, no new required runtime.

## Market repricing and information effects (v0.5.14)

The [executed inquiry](research/market-repricing/README.md) matches actual Treasury nominal offered yields across all 63 decisions, distinguishes arithmetic quote changes from market surprises, and executes a separately frozen real-yield/inflation-compensation extension on qualified same-tenor subsets. Source-qualified data, 63 prior nominal event records reproduced, explicit coverage and regime sensitivities, independent arithmetic replays. The [portable method](skills/astrofinancial-sensemaking/references/market-repricing.md) distinguishes repricing, real yield, inflation compensation, risk premia and rival policy/information effects. No DI/IRS shock series, psychology or celestial fit, no new required runtime.

## Risk bearing and portfolio allocation (v0.5.15)

The [executed inquiry](research/portfolio-allocation/README.md) qualifies four Treasury cash-flow sources, 116,483 selected records, 62/63 complete Copom windows and same-security quantity/effective-price decomposition. Distinguishes settled purchases, early redemptions, contractual cash, new products and allocation shares; retains weak and regime-sensitive relationships and incomplete support. The [portable method](skills/astrofinancial-sensemaking/references/portfolio-allocation.md) distinguishes actual cash allocation from risk-bearing exposure, private beliefs and market repricing. No participant linkage, causal or astrological fit, new required runtime or changes to frozen studies.


## Integrated research synthesis (v0.5.16)

The [integrated inquiry](research/integrated-synthesis-v1/README.md) reconstructs the earlier Petrobras analysis through institutional, expectation and allocation methods and aligns seven completed 2026 Copom events across retained survey, offered-yield, settled-cash and independent geometry records. Recent cases distinguish net allocation from gross purchases, quotes from beliefs, and Western angular from Vedic directed relationships. The [portable synthesis method](skills/astrofinancial-sensemaking/references/integrated-synthesis.md) connects competing mechanisms and discriminating observations. Retained-data synthesis, not independent replication or new celestial fit. Stock catalog identified at metadata level; CSV download blocked. No new required runtime or changes to frozen studies.


## Stock exposure and holder base (v0.5.17)

The [executed aggregate inquiry](research/stock-exposure-v1/README.md) matches five dated official June–October 2026 Treasury releases against retained cash ledgers, with four opening-stock denominators and group-level descriptive redemption intensities. Distinguishes accrual stock from market valuation, net cash from stock change, and registered/active persons from operations. Includes offline replay and a regression test; actual stock CSV inspected (9,193 rows through September 2026, 16 total/group rounding checks); October publication-only; no full quantity reconciliation, participant linkage, causal or celestial fit. No new required runtime.


## Individual-security stock reconciliation (v0.5.18)

The [executed inquiry](research/issue-stock-reconciliation-v1/README.md) reacquires five official aggregate sources and reconciles three monthly transitions at exact title/maturity identity. All 16 aggregate comparisons match earlier retained values to the cent; the four cash sources have new digests, so source vintages are explicit. Decomposes continuing-stock value into quantity, accrual-PU and reporting components, identifies two August maturity boundaries, and obtains 176 eligible quantity comparisons within 0.1 units. Three amortizing Educa+ observations reconcile exactly without subtracting contractual payment quantities; both observed maturity boundaries have exact reported opening-quantity coverage. The distinct evidence classes and limitations are preserved. No market-return, individual motive, causal or celestial claim; no required runtime or frozen-study changes.


## Exposure-conditioned choices and observed opportunity (v0.5.19)

The [executed inquiry](research/exposure-opportunity-v1/README.md) aligns July–September 2026 holdings, settlement and 3,836 quotation rows from five official aggregate sources, preserving exact label and maturity identity. 70 opening issue-months have positive purchase quotations without recorded purchases; 27 purchased issue-months lack an exact quote match; a separately executed label-only sensitivity resolves 24 RendA+ cases at exact maturities, leaving three Reserva cases outside the price feed. Source-linked product-menu, channel and redemption restrictions prevent interpreting those observations as revealed preferences. Separate observed price, actual transaction, eligibility and opening exposure; descriptive intensity, not causal or individual behavior. No new celestial test, required runtime or frozen-study changes.


## Market-valued patrimonial exposure (v0.5.20)

The [executed inquiry](research/market-valued-exposure-v1/README.md) reconciles six official aggregate resources and 236 exact month-end D0 reference-price rows with June–September 2026 stock quantities. All 16 monthly checks match prior observations; all source digests match. The qualified label mapping covers 236 of 240 stock records (97.33–98.67% of accrual stock by month); Reserva is separately excluded under its par-pricing convention. Contrasts market-reference and accrual valuation, continuing quantity and price effects, and same-numerator cash intensity. A second executed comparison aligns two retained Copom cases with same-issue constant-reference-quantity repricing, observed cash quantities and independent Western/Vedic interpretations. Not a closing portfolio balance, return, actor-level behavior or celestial fit. Research-only runner, no new mandatory runtime or frozen-study changes.


## Integrated financial reflexivity (v0.5.21)

The [UK gilt/LDI crisis inquiry](research/reflexive-material-feedback-v1/README.md) applies the existing valuation, agency, subjectivity and synthesis methods to a documented material feedback mechanism: repricing, leveraged balance sheets, collateral deadlines, constrained sales, illiquidity and targeted institutional intervention. Distinguishes pension liability coverage from fund-level NAV and usable liquidity. Seven calculated tropical/Lahiri date references and 23 daily slow-aspect samples support separate symbolic readings; the slow configuration spans different financial phases and is not a discriminating trigger. No inferred participant beliefs, causal effect size, celestial prediction, new mandatory runtime or change to frozen studies.

## Astrological thematic and relational interpretation

The [portable thematic method](skills/astrofinancial-sensemaking/references/thematic-interpretation.md) develops planetary, zodiac and house significations, Western mundane and corporate distinctions, independent Vedic natural/functional lordship, whole-chart relations and qualified timing. The [worked comparison](research/thematic-interpretation/README.md) preserves date-only BB/Petrobras limits and compares two officially timed 2025 FOMC release charts using tropical/Lahiri whole-sign and quadrant sensitivity. The narrow supplied-geometry classifier adds house occupation and classical house-lord paths without a new mandatory dependency. Symbolic research only; no predictive or empirical advantage established.

## Astrological thematic systems and dynamic interaction

The [thematic systems method](skills/astrofinancial-sensemaking/references/thematic-systems.md) composes differentiated house domains, actual carrier lords, independent Western aspects and Vedic directed contacts, and structural versus temporal changes alongside separate financial mechanisms. The [UK gilt scheduled-auction inquiry](research/thematic-systems/README.md) executes 17 windows across four frame/system conventions and shows that instrument/time-slot confounding defeats an attractive asset-specific house interpretation. Research-only replay; no new mandatory runtime, financial fit or causal claim.

## Astrological thematic evolution

The [thematic evolution method](skills/astrofinancial-sensemaking/references/thematic-evolution.md) develops emergence, persistence, recurrence, incomplete approaches and transformation of symbolic relations over months/years. The [executed seven-year comparison](research/thematic-evolution/README.md) uses 2,557 dates, the retained 56 Copom decisions, a 288-day fixed FOMC reference and date-qualified BB/Petrobras relationships, with orb/house/clock distinctions and structural joint-contact feasibility. It is qualitative research, not a new empirical model or forecasting claim; no new mandatory dependency.

## Integrated longitudinal corporate practice

[BBAS3 × PETR4, 2019–2025](research/integrated-bb-petrobras-longitudinal/README.md) exercises the existing financial, Western and Vedic thematic methods on 28 accounting quarters, two focal companies and sector peers, 2,557 daily reference dates and eight date-qualified anchor candidates. It contrasts credit-loss recognition, operating cash/production and accounting realization; retains alternative-anchor and filing-clock sensitivity and structural zero results. This is historical interpretive practice with executed geometry, not an empirical return model or new mandatory skill.

## Substantive financial mechanism and thematic mediation

[BB credit-risk realization and Petrobras investment-to-cash realization](research/financial-mechanism-thematic-mediation/README.md) exercises the existing methods using 2024–25 disclosures, Itaú and PRIO cash/stock bridges, guidance and capital decisions, and a first-half 2026 changed case. Includes executed financial reconciliation, independent Western/Lahiri replay, reporting-vintage and structural-zero constraints. No predictive model, causal mediation claim or new mandatory Skill.

## Human-mediated thematic realization

[March 2023 US banking stress](research/human-mediated-thematic-realization/README.md) compares published household information experiments, attention and actual interbank payment evidence with executed lending-stock and Treasury-yield comparisons and independent Western/Lahiri release-chart histories. Preserves co-timed but institutionally distinct decisions, timing counterexamples, and the difference between communication, belief, action and material capacity. No new fitted model, participant-data linkage or mandatory Skill.

## Subjective judgment and material action

[Judgment quality and successive horizons](research/subjective-judgment-action/README.md) reanalyses retained matched household observations using delayed historical base rates, calibration/resolution decomposition, and a changed travel-opportunity case. It implements a three-wave linked follow-up with synthetic controls; real microdata execution remains blocked. No new participant evidence or astrological fit is claimed.

## Longitudinal human judgment and behavioral adaptation

[Executed successive-horizon research](research/longitudinal-behavioral-adaptation/README.md) resolves the earlier workbook blocker: exact source recovered, 5,412 matched three-wave origins and 28,529 complete category chains. Historical bin calibration and past-purchase/current-judgment joint estimates improve tested retrospective comparators. A financial-circumstances extension loses most apparent benefit under matched shrinkage and unsplit re-estimation. Three isolated actual research jobs; source-linked aggregate outputs, no new participant profiles or celestial fit.

## Subjective experience and the cost of behavioral adaptation

[SHED adaptation-cost study](research/subjective-cost-adaptation/README.md) executes 2023–2025 weighted cross-sections and adjacent-year panels, contrasting full payment with or without difficulty, compensating actions and later financial experience. Includes data-vintage and panel-weight qualification, imputation sensitivity, and an independent astronomical collection-window support check. No inferred causal cost or celestial exposure.

- [Redistribution of financial burdens](research/redistribution-financial-burdens/README.md): executed Brazilian credit stock/flow, borrower-cohort evidence, fuel mix and blend scenarios, issuer bridges, and bounded independent date-window geometry.

## Observed fuel composition and supply transmission

[Executed E27/E30/E32 inquiry](research/observed-fuel-composition/README.md) uses 16,290 distinct laboratory ethanol assays, 45 months of sales/production and 890 state-month price/share changes. Separates measured composition, legal standards, grade scenarios, actual upstream production and issuer attribution. No causal or celestial forecast claim.

## Astrological thematic intelligence and economic systems

[Five-industry, ten-company comparative inquiry](research/astrological-thematic-intelligence/README.md): actual tropical and Lahiri chart profiles, present and 2027 geometry, 74-issuer dyad incidence, source-linked financial mechanisms, rival thematic architectures and generative cross-industry possibilities. Distinguishes joint, distributed and convergent contacts; all 26 evaluable pair/class screens fail the exclusive-episode heuristic. No predictive fit or new mandatory Skill.

## Astrological thematic differentiation and transformation

[Executed long-window and institutional-development inquiry](research/thematic-differentiation-transformation/README.md): 6,939 dates, exhaustive 144-state Vedic equivalence, seven historical-only stricter Western Jupiter pair-support cases, 48 known financial comparisons, and documented BB credit/renegotiation and Petrobras portfolio transformations. Identical geometry and different meaning, constructive arrangements and realized outcomes, and incremental-information limits remain separate.

## Astrological thematic realization

[Executed realization and vintage qualification inquiry](research/thematic-realization/README.md): twelve original-vintage Petrobras systems, first oil vs revised schedule vs actual capacity, BB credit-cost and restructuring bridges, twenty independent date-window focal comparisons, and two executed CVM archive audits of 68 issuer-references. Distinguishes potential, mediation, realization and frustration; 40 unambiguous original-version candidates, no qualified predictive fit. Fixed prospective operational observations, no trade or causal claim.

## Thematic development and economic feedback

[Executed feedback inquiry](research/thematic-development-feedback/README.md): 2023–25 Petrobras reserve and standardized-measure bridges, developed-reserve conversion, decommissioning provision, BB exact prudential-capital/RWA decomposition and fixed-threshold sensitivity, seven independently sampled Western/Lahiri release-date cases, and recovery of all 28 unresolved original CVM filing locators. Three sampled document archives delivered; subsequent inspection blocked, no original values newly qualified. Retains material feedback observations and limitations without a predictive fit.

## Human-mediated thematic anticipation — research-direction correction

The [PR #55 prospective calendar](research/prospective-thematic-development-2027/README.md) and [verification and market-expectation inquiry](research/prospective-thematic-development-2027/VERIFICATION-AND-EXPECTATIONS.md) retain reproducible corporate-anchor geometry, sensitivity and illustrative financial evidence. The [dated correction](research/prospective-thematic-development-2027/RESEARCH-DIRECTION.md) restores [human-mediated thematic anticipation](skills/astrofinancial-sensemaking/references/integrated-prospective.md#human-mediated-thematic-anticipation) as the preferred perspective for broad company and market development, while preserving corporate charts as comparative hypotheses. Distinguishes material circumstances, situated human activity, economic realization, expectation revision and stock-market outcomes; no new predictive evidence, participant study or mandatory Skill.
