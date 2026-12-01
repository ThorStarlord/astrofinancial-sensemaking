# Expectation, surprise and belief revision

Status: executed comparative historical survey and market-reference investigation, explicit conditional guidance cases, and independent 2026 geometry; no market-implied surprise measurement, causal or astrofinancial fit. As of 2026-12-01. Resume v0.5.12 `8e2cecd6f977c8c604bbc821ce3f9c6183cd784e` ([canonical validation](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46722879666)). [Frozen protocol](PROTOCOL.md), [ledger](meetings.json), [guidance cases](guidance.json). Reuse [agency and institutional mediation](../agency-institutional-mediation/README.md), [information interpretation](../information-interpretation/README.md), [event-conditioned research](../event-conditioned/README.md). The 56 base-0 historical observations and their a1/a5 analysis were already established; new capability is the two-base comparison, ten-reference-day persistence, eventual next-target error, seven completed 2026 decisions, index context and conditional guidance. Historical public outcomes were already known. Do not call this confirmatory research.

## Source qualification and execution

[Actual run 46725311044](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46725311044), job 142921509758, revision e6acbbd14a6f85ef9fe260900ecfa2bb552a7fe2. [Source/qualification receipt](source-receipt.json), [63 retained event records](event-rows.json), [all summaries](summary-all.json), [2019–25](summary-2019_2025.json), [2026](summary-2026.json), [excluding 2020](summary-excluding_2020.json). Official [Focus Selic meeting-specific resource](https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado/resource/27f17add-29cd-446d-8c1a-7194b53dc790), ODbL; entity and fields verified via metadata. 18 bounded requests: 17,673 distinct date/label/base records (base 0: 10,385; base 1: 7,288); 7 old base-0 hashes identical and 336 earlier output values matched exactly within numerical tolerance. 2019–25 base0 total 9,113, new 2026 1,251, separate Dec 2024 R2/2025 21. Base 1 empty 2019/20, partial 2021 (798), absent for meetings 220–237, not zero; complete current and next-selected snapshots for other 45 meetings. All 45 matched base-1 current counts smaller. The standard [Focus report](https://www.bcb.gov.br/controleinflacao/relatoriofocus) is a weekly publication using a rolling 30-day calculation; exact resource-specific base-1 inclusion window was not independently verified, so retain numerical codes. Data date is calculation/reference date, not exact response submission or originally verified public release. Current-vintage historical aggregates, not a participant panel.

All 63 actual targets checked against BCB [historical target table](https://www.bcb.gov.br/controleinflacao/historicotaxasjuros?lang=pt) / SGS 432 on decision and official effective dates (four prior macro source digests matched). The 2026 official additions 276–282, five cuts and two holds, are complete through Nov 4. Next meeting 283 (Dec 9) is future; R8/2026 is a forecast target only, no outcome. FX SGS 1 reference dates define p5/p1 strictly before, a1/a5/a10 strictly after the decision, fixed same next-meeting target throughout. All selected a10 dates precede the next decision. The prior 3 holiday encoding differences remain documented in earlier study; no new effective-time inference. BCB source values are aggregate forecasts, not a risk-neutral futures probability.

Actual Ipeadata GM366_IBVSP366 nominal Ibovespa close series (not a proxy fund), 1,970 candidate BVMF sessions, all present, 15 non-session extras (14 already identified in previous 2022–25 work and Saturday 2026-08-22), 6,366 outside interval non-null dates excluded without using values; source digest identical to prior index response despite query filter. For 63 decisions, complete close-to-subsequent-window candidate sessions. No independently verified historical closing time or original point-in-time release; same-day and following date changes are not causal or intraday. The additional index a10 close comparison in the executed runner extends the predeclared one/five-session index comparison; report it as descriptive supplemental (not a new primary endpoint). No raw index observations retained. FX reference-day and exchange close clocks differ. No underlying stock series used; prior equity gate intact.

Independent JavaScript arithmetic reconstruction verified 7691 scalar checks including all 63 event discrepancies, revisions, grouped summary fields, eventual errors and persistence, paired base comparisons and 35 geometry classification/angle checks. [Offline replay](replay.mjs) reproduces these from retained results; this is arithmetic agreement, not independent source validation or replication of the causal mechanism. The Python acquisition jobs exercised real sources; geometry separately completed.

## Distinguish three information objects

1. Actual change in announced target relative to previous target.
2. Discrepancy relative to a specified historical aggregate forecast, with target identity, calculation base and reference date.
3. Risk-neutral market rate-path repricing around an announcement, and further identification of a pure monetary shock vs information revealed by the authority.

The BCB report [Transmissão da Política Monetária por meio do Crédito](https://www.bcb.gov.br/content/publicacoes/outras_pub_alfa/relatorio_canal_transmissao_politica_monetaria.pdf), pp. 43–44, explains why it uses DI futures rather than survey forecast errors. It compares the next-session DI future rate to the pre-event forward rate for the matching remaining maturity, restricts maturity to more than 10 and less than 40 days to limit competing Copom events, and treats below-5bp movements as noise in its own design. PU settlement is not exact closing price or intraday; market rate-path surprises are not automatically exogenous shocks. This is a source-qualified method, not executed here: no permissioned exact DI futures/forward panel or independent market-implied surprise series was acquired. Do not substitute current-target median discrepancy or broad index move for that series. [Bastone and Ferreira (2026), TD705](https://ideas.repec.org/p/cdp/texdis/td705.html) report two factors for 158 announcements 2005–24, differentiated target/path dynamics and confounding global news; [Goncalves et al. (2025)](https://www.elibrary.imf.org/view/journals/001/2025/048/article-A001-en.xml) describe interbank-rate changes, risk premia and Friday survey updating. These external studies are distinct, not newly reproduced; they motivate the next data qualification. [Bolhuis, Das and Yao (2024)](https://www.elibrary.imf.org/view/journals/001/2024/224/article-A001-en.xml) report Brazilian one-year DI fixed-float swap repricing and a shock/information decomposition through 2022; data availability and rights remain unqualified, not a source of actual rows in this inquiry.

## Observed revisions and persistence

All 63 base-0 decisions: 54 exact, nine nonzero (all absolute 25bp; five above, four below); base1 41 exact, four nonzero on 45 matched, one disagreement (Nov 4, 2026). 44/45 discrepancy sign agreement, 40/45 both exact; 18 missing base1 records not treated as zero. In 2026 all seven base1 medians match decisions, six base0 match. 45 matched-case mean absolute next-horizon revisions for base0 vs base1: a1 .0250/.0264pp, a5 .0778/.0722pp, a10 .0833/.0667pp. At a1, 37 and 34 matched observations respectively have unchanged median but changed cross-sectional dispersion. At a10, 30 each. These are distribution changes; no within-person measurement. Base1 smaller counts do not demonstrate individual uncertainty, participation change, or better information.

Mean absolute revision of **fixed next-meeting median** (percentage points), with sign retention at a10 conditional on nonzero revision at a5 (relative to p1):

| Base | Decision discrepancy | n | a1 | a5 | a10 | a5 sign retained at a10 |
|---|---|---:|---:|---:|---:|---:|
| 0 | all | 63 | 0.0179 | 0.0754 | 0.0952 | 16/16 |
| 0 | exact | 54 | 0.0116 | 0.0393 | 0.0463 | 8/8 |
| 0 | nonzero | 9 | 0.0556 | 0.2922 | 0.3889 | 8/8 |
| 0 | above | 5 | 0.1000 | 0.3760 | 0.4000 | 5/5 |
| 0 | below | 4 | 0.0000 | 0.1875 | 0.3750 | 3/3 |
| 1 | all | 45 | 0.0264 | 0.0722 | 0.0667 | 10/11 |
| 1 | exact | 41 | 0.0107 | 0.0427 | 0.0366 | 6/7 |
| 1 | nonzero | 4 | 0.1875 | 0.3750 | 0.3750 | 4/4 |
| 1 | above | 3 | 0.2500 | 0.4167 | 0.4167 | 3/3 |
| 1 | below | 1 | 0.0000 | 0.2500 | 0.2500 | 1/1 |

Base0 16 of 63 a5 medians change; all 16 retain sign at a10. Base1 11 of 45 a5 medians change; 10 retain sign, one returns to zero. There are no observed reversals of nonzero a5 revision sign at a10. Base0 a10 mean abs revision .3889pp when discrepancy nonzero (n=9) vs .0463pp when exact (n=54); excluding 2020, .3571 (n=7) vs .0469 (n=48). Base1 groups n=4 and 41, .3750 vs .0366. These are conditional descriptive means with small and nonrandom groups; do not claim causal adjustment, psychological persistence, generalization or significance. Same-direction aggregate changes can reflect turnover or rolling responses; no matched subjects. In 2026 a5 signs agree only 3/7 across calculation bases; sample/eligibility differences matter.

Eventual known next-decision target absolute median error, same complete events within each base (62 base0, 44 base1; final future outcome excluded): base0 p1 .1532pp → a1 .1391 → a5 .0968 → a10 .0766; base1 .1136 → .0895 → .0739 → .0682. This is retrospective error of successive observed forecasts against same later outcomes, not ex ante strategy performance; different samples, no comparison of base-level superiority. Smaller errors later compatible with more information, proximity and other concurrent news. Base0 exact group .1111 → .0833; nonzero group .4375 → .0313 among eight with known next outcomes; selection and policy persistence remain rivals.

| Decision | Actual % | Base0 prior % | Base1 prior % | Discrepancy bp 0/1 | Fixed next target | a10 revisions pp 0/1 |
|---|---:|---:|---:|---:|---|---:|
| 2026-01-28 | 15.00 | 15.00 | 15.00 | 0 / 0 | R2/2026 | 0.0000 / 0.0000 |
| 2026-03-18 | 14.75 | 14.75 | 14.75 | 0 / 0 | R3/2026 | 0.2500 / 0.2500 |
| 2026-04-29 | 14.50 | 14.50 | 14.50 | 0 / 0 | R4/2026 | 0.0000 / 0.0000 |
| 2026-06-17 | 14.25 | 14.25 | 14.25 | 0 / 0 | R5/2026 | 0.0000 / 0.0000 |
| 2026-08-05 | 14.00 | 14.00 | 14.00 | 0 / 0 | R6/2026 | -0.2500 / 0.0000 |
| 2026-09-16 | 13.75 | 13.75 | 13.75 | 0 / 0 | R7/2026 | -0.2500 / -0.2500 |
| 2026-11-04 | 13.75 | 13.50 | 13.75 | 25 / 0 | R8/2026 | 0.2500 / 0.0000 |

November 4: prior base0 13.50, base1 13.75, actual hold 13.75. The R8/2026 next-target median base0 rises from 13.50 to 13.75 at a1 and remains at a10; base1 stays 13.75 throughout. Base0 p1 next-horizon SD .2202→.1457pp, base1 .1694→.0487pp. No December outcome observed. This makes the event/discrepancy distinction concrete: the same hold can be unexpected relative to one aggregate and exact relative to another.

## Conditional guidance, not promises or shocks

[March 20, 2024 announcement](https://www.bcb.gov.br/detalhenoticia/18114/nota) expected another 0.50pp cut conditional on the scenario. [May 2024 minutes](https://www.bcb.gov.br/publicacoes/atascopom/08052024) describe the changed macro/inflation context, five votes for 0.25pp vs four for 0.50pp and competing evaluations of the reputational cost of departure versus the credibility of the inflation objective. Conditional implied target 10.25%, actual 10.50%. The source-event forecast median remains 10.25% through a10 in both bases; by the May p1 date both 10.50%, so actual deviation from March's conditional path is **not** a same-target median discrepancy by May.

[December 11, 2024 announcement](https://www.bcb.gov.br/controleinflacao/comunicadoscopom/20457) and [minutes](https://www.bcb.gov.br/publicacoes/atascopom/11122024) indicate two conditional 1pp increases from 12.25%. Actual January/March targets 13.25/14.25. A separate R2/2025 cross-year request recovers both bases in Dec 2024; no inference of exact surprise timing or unconditional commitment. The path level and subsequent revisions are differentiated by horizon; guidance itself is an observation, path revision may reflect other news. A documented decision is not evidence of each investor's actual reception.

| Source→target meeting | Base | Conditional % | Source p1→a1→a5→a10 median % | Target p1 % | Actual % |
|---|---|---:|---|---:|---:|
| 261→262 | 0 | 10.25 | 10.25 → 10.25 → 10.25 → 10.25 | 10.50 | 10.50 |
| 261→262 | 1 | 10.25 | 10.25 → 10.25 → 10.25 → 10.25 | 10.50 | 10.50 |
| 267→268 | 0 | 13.25 | 12.75 → 12.75 → 13.25 → 13.25 | 13.25 | 13.25 |
| 267→268 | 1 | 13.25 | 12.75 → 12.75 → 13.25 → 13.25 | 13.25 | 13.25 |
| 267→269 | 0 | 14.25 | 13.25 → 13.50 → 14.00 → 14.25 | 14.25 | 14.25 |
| 267→269 | 1 | 14.25 | 13.50 → 13.50 → 14.25 → 14.25 | 14.25 | 14.25 |

## Independently observed markets

All 63 index and FX event windows are present. Base0 exact group (54) vs nonzero (9) absolute daily IBOV log change mean 1.1087% vs 1.1917%, FX .6719% vs 1.2794%. Over five subsequent dates IBOV 2.2296% vs 3.7354%, FX 1.7378% vs 2.1436%. Exclude 2020, one-day IBOV comparison reverses (1.1163 vs 1.0568), FX remains .6599 vs 1.1315. The signed and absolute aggregates and groups are retained, not tests or matched causal effects. Index and FX do not identify a surprise or its transmission. Currency positive means BRL depreciation relative to USD; no causal link from same-date comparison.

## Independent astronomical reference geometry

[Geometry job 142921509272](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46725311044/job/142921509272), Swiss Ephemeris 2.10.03 Moshier, tropical geocentric apparent and explicit Lahiri; seven 2026 events at 21:30 UTC reference, not actual release timestamp. [Geometry](geometry-result.json); Western fixed Moon 2/7 and Mercury–Saturn hard 6° 1/7; Lahiri Saturn whole-sign directed drishti to Mercury 1/7, Moon 2/7; 35 arithmetic/flag rechecks. Symbolic candidates: persistence vs revision, restraint or delayed realization. Distinct traditions, reference-time not actual reception; no model fitted, small support. No celestial causal link inferred. A future study needs independently observed subject state/action, pre-information availability, same-target outcomes, ordinary rivals, independently qualified market rate-path measures and prospective predeclared support. Never infer individual beliefs, confound belief-framing with celestial effect, or pool these calendar classifications with spent financial observations. Earlier prospective December 2026 outcomes are not mature; original frozen records unchanged.

## Continuation

Select the next material responsibility: actual market-implied target/path surprise qualification using permitted DI/IRS histories or a licensed derived research dataset, explicit contract tenor/roll and business-day forward conventions, date/announcement clocks, pricing and risk-premium rivals. If qualified data are unavailable, retain not evaluable and use separately identified public aggregate macro/credit inquiry. Do not force a new asteroid/planet feature, change previous frozen data gates, or turn these observed relationships into trades. No new required runtime or background monitoring.
