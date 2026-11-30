# Corporate astrological identity and comparative resonance

Executed 2026-11-30. Continuation of the [Ibovespa natal atlas](../corporate-natal-resonance/README.md); no changes to prior charts, frozen historical price protocols or December calendar. Symbolic and astronomical research only; no financial prediction.

## 1. Wider candidate inventory

The [initial run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46521606223) failed because CNPJ alone was not unique in the daily regulator register. The [corrected successful execution](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46521671492) uses CNPJ plus CVM code, deduplicates identical selected registration records, rejects conflicting pairs, and joins the latest FCA forms to the daily CVM registry. Executed revision fbc0555c155a92a616a2ec7f8e95e5df6e7ab009. FCA archives have the exact prior hashes; CAD SHA-256 51a9406d74a9bf522633966a3fd214701fa9fb997dbd3953f8d4e500f48ec9a3. CAD: 2681 input rows, 2570 unique issuer/code pairs, 111 duplicate rows, zero conflicting pairs and zero invalid keys in the corrected join. Source fields are retained in [qualified-catalog.json](qualified-catalog.json), with excluded rows, source hashes and audit summary; JSON reconstructed from the executed log, not asserted byte-identical to temporary input.

Initial 443 unambiguous FCA rows across 331 issuers: 317 ordinary, 111 preferred, nine units, five subscription warrants, one BDR. Six additional ambiguous identifier groups excluded before those 443. Thirty of 443 fail active/category/security-type/register checks (overlapping reasons). Initial qualified set: 413 rows, 310 issuers; 299 ordinary, 105 preferred, nine units. **Secondary identifier audit:** four numeric identifiers cannot be treated as B3 ticker symbols (000000, 022055, 023175, 25585); MGLU3 is labelled preferred in the FCA record despite its conventional ordinary suffix. Do not infer a substitute identifier or change the reported class. Final inventory: 409 ticker-like candidates, 306 issuers, of which 408 candidates/305 issuers are conventionally class-consistent; suffix screening does not independently establish security rights or live listing. See [ticker index](ticker-index.md) and [ticker audit](ticker-audit.json). The five originally unmatched Ibovespa tickers remain missing from this regulator join; their independently recovered issuer dates are in the previous atlas.

167 of the 413 first-pass rows (114 issuers) have divergent FCA/CAD constitution fields; five have absent valid CAD constitution dates. 165 of 409 ticker-like rows retain date conflicts/missing CAD dates. Seven first-pass trading dates fall on weekends, 128 differ from listing date and 206 are shared. These are not verified birth events. Use primary documents to resolve which legal acts the dates represent; the CAD alternative dates have not been calculated in this episode. Keep both source dates; do not choose by outcome fit.

The 413 first-pass records reference 588 distinct event dates, including 134 identical pre-existing atlas date records reused without change and 454 new computed dates. The 409 ticker-like records reference 581 dates, and the 408 class-consistent shortlist references 579. New date charts are retained in `wide-charts-1.json` through `wide-charts-10.json`; existing charts remain in the original atlas. Full date-only geometry can be retrieved with `python research/comparative-resonance/lookup.py BBAS3`. Numeric records are retained for transparency, not exposed as ticker matches. No raw regulatory archives or private/personnel fields retained. The complete live B3 roster, suspension/liquidity status and true security-specific first-trade dates remain unverified. The B3 [daily bulletin page](https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/historico/boletins-diarios/pesquisa-por-pregao/pesquisa-por-pregao/) expressly prohibits automated data collection; no exchange scraping or circumvention was performed.

## 2. Institutional and sector-peer synastry

Reuse the original chart calculation method: 121 quarter-hour samples over a 30-hour UTC date envelope, Western apparent geocentric tropical longitudes, separate Lahiri classical sign positions. Cross-chart uncertainty varies both natal times independently (121 x 121), with prior major 5-degree/minor 2-degree orbs. Cross-epoch tropical-of-date geometry is a symbolic zodiac convention, not a physical simultaneous angular relation. Three national institutional events selected by legal meaning, not results: [imperial constitution 1824-03-25](https://www2.camara.leg.br/legin/fed/consti/1824-1899/constituicao-35041-25-marco-1824-532540-norma-pl.html), [Republic decree 1889-11-15](https://www.planalto.gov.br/ccivil_03/decreto/1851-1899/d0001.htm), [Federal Constitution 1988-10-05](https://www4.planalto.gov.br/legislacao/legis-federal/constituicao). The imperial anchor is historical context, not a claim about modern federal control. Core BBAS3/PETR4 legal anchors and ITUB4/PRIO3 FCA dates unchanged; three changed-anchor contrasts retained. No houses or precise times.

Independent financial rationale: [BB ownership](https://ri.bb.com.br/faq/propriedade/) identifies the Union as controller; [Petrobras 2024 20-F](https://www.sec.gov/Archives/edgar/data/1119639/000129281425001352/pbrform20f_2024.htm) identifies federal majority voting control and possible divergences between public policy and minority investor objectives. [Law 13.303/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/lei/l13303.htm) establishes mixed-economy corporate governance and public-interest obligations. Policy transmission occurs via governance, credit/provisions, pricing, capital expenditure and distribution decisions, not through a chart. ITUB4 and PRIO3 are private sector comparators (banks/oil), not fully matched financial controls; historical ownership, exposure, industry and liquidity need point-in-time validation. Do not back-project current ownership without evidence.

Stable Western inter-chart aspect counts (all primitive families; these are not scores):

| Institutional date | BBAS3 | PETR4 | ITUB4 | PRIO3 |
|---|---:|---:|---:|---:|
| 1824 | 28 | 21 | 25 | 24 |
| 1889 | 27 | 24 | 27 | 32 |
| 1988 | 31 | 25 | 30 | 19 |

Private PRIO has the highest count against the Republic proclamation; private ITUB has nearly the same count as BB against the 1988 constitution. No consistent abundance of stable edges uniquely characterizes both federal-controlled companies. The 1988 Jupiter–BB Saturn conjunction (sampled deviation 4.223758–4.299615 degrees) offers a symbolic expansion/constraint question; 1988 Saturn–PETR Mars conjunction (0.666011–1.262743 degrees) suggests a symbolic institution/industrial action question. The latter chart also has reciprocal Lahiri seventh-sign Sun contacts with the constitution. Compare, e.g., 1988 Jupiter–ITUB Mars conjunction and 1988 Saturn–PRIO Pluto conjunction; these symbolic analogies are not ownership proof. Different institutional anchors, network size, epoch/generational patterns and alternative corporate dates materially change the comparison. Preserve all 15 pair results and both directed Vedic orientations in synastry shards, including separate cross-chart activation counts.

## 3. Distributed activation and longitudinal recurrence

Explicit new astronomical comparison, not a replay of v1 session closes: 2483 BVMF calendar dates 2016-01-04 to 2025-12-30, fixed **21:00 UTC reference** (not a verified historical close), 1734 in 2016–22 and 749 in 2023–25. Date hash 9ec16e021f661c99f16c9bf8c265564429851a09f56863f5d5db3b921076d1d4. Versions Swiss 2.10.03 Moshier, NumPy 2.3.5, exchange-calendars 4.13.1. Actual source fingerprints in longitudinal-meta.json. No prices or outcome labels. Reuse existing stable natal edges, excluding natal Moon; contact angles, 3-degree major and 2-degree H5/H7/H8 transit orbs unchanged. Western and Vedic screens separate. Single-body activates both endpoints. Distributed uses two distinct bodies from Moon/Jupiter/Saturn on the same edge, either assignment; distributed-only excludes any single-body whole-edge activation on that date in the same family. Not merely two unrelated contacts. Inter-chart Vedic activation deduplicates endpoint pairs while preserving directional source relations in synastry output. The method is geometric, not a traditional forecast rule.

| Core issuer | Major supportive single-body / extra distributed-only | Major challenging single-body / extra distributed-only | Vedic directed single-body / extra distributed-only |
|---|---:|---:|---:|
| BBAS3 | 683 / 124 | 356 / 146 | 1101 / 340 |
| PETR4 | 1132 / 245 | 436 / 48 | 383 / 395 |
| ITUB4 | 621 / 60 | 268 / 91 | 776 / 168 |
| PRIO3 | 1028 / 155 | 825 / 140 | 465 / 432 |

All-date counts; different families overlap, and pair options mechanically expand exposure. H5 yields no extra distributed-only date across the core, H7 yields 2/4/8/0, H8 yields 8/0/4/0 (BB/PETR/ITUB/PRIO). Do not infer predictive synergy. Slow-body duration can be misleading: BB's 1101 Vedic single-body dates form only six contiguous runs, Petrobras's 383 form three; these runs themselves are not proof of statistical independence.

### Exclusive support in the later reference window (749 dates)

| Pair | Moon major-support A-only / B-only dates | Runs A/B | Extra distributed-only support A-only / B-only dates | Runs A/B |
|---|---:|---:|---:|---:|
| BBAS3 / PETR4 | 75 / 122 | 75 / 118 | 30 / 100 | 17 / 41 |
| BBAS3 / ITUB4 | 75 / 79 | 75 / 79 | 43 / 47 | 21 / 15 |
| PETR4 / PRIO3 | 70 / 54 | 70 / 54 | 107 / 28 | 42 / 15 |

These six comparisons clear the prior *geometric screen* of 20 exclusive dates and ten runs on each side in the 2023–25 reference period. This is not a power calculation or untouched financial holdout. Earlier comparison at exact 2024–25 closes remains intact. Among earlier 2016–22 reference dates, BB/ITUB extra distributed support has only 13 private-exclusive dates, so do not claim full two-window adequacy for that comparison. Anchor sensitivity remains strong: replacing ITUB's 1943 date with the 2008 association changes Moon supportive activation to entirely disjoint sets in 2023–25 (79 vs 170 dates). BB legal-vs-heritage alternatives overlap on only 18 dates, with 57 vs 46 exclusive; PETR legal-vs-law overlap on 85 with 37 vs 10 exclusive. A single chosen corporate identity cannot be treated as established.

Next empirical candidate: prioritize major supportive Moon activation as simpler, compare distributed-only incremental exposure and challenge-family as explicitly separate hypotheses. Do not fit yet; the original recent-equity price/adjustment gaps remain, the older BovDB route ends June 2024, and this reference-time geometry is not historical market-close geometry. A new predeclared financial design needs actual qualified adjusted prices, historical close conventions, ownership/sector and release-time controls, exposure-size controls, swapped/rotated placebos, chronological evaluation with dependence-aware inference, and independent prospective evidence. No claim of significant association.

## 4. Reproduction, navigation, and rights

- `qualify_universe.py OUTPUT` retrieves FCA and CAD, no B3 automation.
- `compare_resonance.py OUTPUT` uses that catalog and prior retained charts with pinned optional astronomy/calendar dependencies; outputs chart, synastry and longitudinal result records. A new acquisition can change source hashes; compare actual revisions.
- `qualified-catalog.json`, `ticker-audit.json`, `ticker-index.md`, `lookup.py`: wider research universe.
- `anchor-charts.json`, `longitudinal-results.json`, `longitudinal-meta.json`, `contrasts-1.json`, `contrasts-2.json`, `synastry-1.json`–`synastry-3.json`: complete executed core/alternative/institutional results. 15 synastry pairs, 10 anchors, six pair contrasts, no price data.
- [Portable comparative method](../../skills/astrofinancial-sensemaking/references/comparative-resonance.md) transfers the lessons into the skill rather than bundling the repository atlas.

Database material derived from **Comissão de Valores Mobiliários — CVM** [FCA](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fca) and [CAD](https://dados.cvm.gov.br/dataset/cia_aberta-cad), made available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/); original scripts and portable method retain repository code license. Prior atlas terms preserved, no proprietary engine or source archive redistributed. No empirical stock prediction, trade recommendation, or native-host qualification.
