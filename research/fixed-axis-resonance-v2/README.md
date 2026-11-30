# Fixed Axis Resonance — development episode II

Record BR-2026-11-03. As of 2026-11-30. Parent: [fixed-axis v1](../fixed-axis-v1/README.md), canonical base `156bd716aaea1c3d20fd227986d8f4c4a857ab23`. Research modes: astronomical exposure discovery, prospective descriptive evaluation, and portability repair. This is not financial evidence for astrology.

## Decisions and limits

Preserve the v1 historical peak and absolute-return protocol; do not replace its endpoint, split or comparator with a better-looking retrospective hypothesis. Separate slow structural exposure (Jupiter/Saturn), recurrent cyclical exposure (Sun), and event exposure (Moon). For each frame independently, map Taurus/Scorpio to axis A, Leo/Aquarius to axis B. Whole-sign bounds are half-open; opposite signs share an axis. A structural activation means the Moon shares an axis with at least one of Jupiter or Saturn; a cyclical activation means it shares the Sun's axis. Categories are mutually exclusive: nonfixed, fixed-only, cyclical-only, structural-only, both. Separately describe distance within 5 degrees inclusive of the fixed midpoints (45, 135, 225, 315 degrees), not a fitted orb. Do not treat whole-sign co-membership as an exact conjunction/opposition or as Vedic graha drishti. The hierarchy is an author-selected hypothesis construction, not a sourced traditional forecasting rule. See v1 symbolic sources and the [skill interpretation boundary](../../skills/astrofinancial-sensemaking/references/interpretive-methods.md).

The Western tropical and Vedic Lahiri frames use shared apparent geocentric ecliptic coordinates with distinct reference frames. Both represent the same sky. Independent conventional financial explanations remain the primary comparator; never turn shared geometry into independent replication.

## Executed astronomical coverage audit

Used the same 501 scheduled B3 closes as v1, 2024-01-02 to 2025-12-30. Recovered the exact prior private CSV SHA-256 `3e1eb851f86e93bfae197798dce8a5a7fadcec1ba238b88f4af25f9879320a05`. Locally calculated Sun, Moon, Jupiter and Saturn with Swiss Ephemeris 2.10.03 Moshier mode and Lahiri SIDM_LAHIRI using calc_ut and explicit returned flag checks. Recomputed tropical Sun/Moon and Lahiri Moon columns agreed **exactly at nine decimal places** with all 501 prior rows. The v1 USNO comparison checks relative phase only; no new independent absolute-planet or ayanamsha validation is claimed. No Swiss source, library or kernel distributed. Historical eight-longitude CSV SHA-256 `41efb6ddab75feeb8f5a54acf4b884ceca09a882a8620b08e2634a6e9723d4fa`. Private calculated output only; the repository contains classification code and summary, not raw restricted price data.

| Exposure | Tropical | Lahiri |
|---|---:|---:|
| Nonfixed | 324 | 339 |
| Fixed-only | 127 | 54 |
| Cyclical-only | 28 | 9 |
| Structural-only | 17 | 81 |
| Both | 5 | 18 |
| Taurus–Scorpio Moon | 89 | 81 |
| Leo–Aquarius Moon | 88 | 81 |
| Midpoint distance <= 5 deg | 62 | 50 |
| Jupiter in fixed sign | 100 | 257 |
| Saturn in fixed sign | 0 | 311 |
| Moon shares Jupiter's axis | 22 | 49 |
| Moon shares Saturn's axis | 0 | 50 |
| Changes in pair of Jupiter/Saturn axis states | 1 | 3 |
| Consecutive-session runs of both category | 2 | 10 |

Five tropical joint-exposure rows in two runs and eighteen Lahiri rows in ten runs, with only one/three slow-regime changes, do not justify fitting a multi-layer interaction model. Runs are contiguous market-session groupings, not independent samples. Long-run state may proxy for calendar or financial regimes. **Owner decision:** keep v1 simpler lunar model primary; freeze a descriptive prospective calendar, defer slow-planet regression until a longer qualified dataset and power assessment are available. No historical market outcomes were acquired in this episode; these are astronomical exposure counts, not peak counts.

## Frozen prospective December 2026 calendar

[Machine-readable calendar](december-calendar.json), frozen 2026-11-30 before December outcomes. Blob `c4b09981f72d325100bec62cc540acca6e63b29f`. Twenty scheduled regular B3 sessions at 18:00 America/Sao_Paulo (21:00 UTC); exclude weekends and Dec 24, 25, 31 per [B3 2026 calendar](https://www.b3.com.br/pt_br/noticias/calendario-de-negociacao-da-b3-confira-o-funcionamento-da-bolsa-em-2026.htm) and [cash equity closing schedule](https://www.b3.com.br/main.jsp?doui_processActionId=setLocaleProcessAction&locale=pt_BR&lumA=1&lumII=8A80CB81633FBF0B0163402B3B335F48&lumPageId=8A6882694E91F2D4014E9248DBB001D4). Calculated using the same local route, December eight-longitude CSV SHA-256 `27742860c45b0b36ae09242a850355ed5d8dd0f678bccf11c415eb9bd6b2b238`. The schedule is prospective and conditional on actual sessions not changing.

| Frame | Taurus–Scorpio dates (Dec) | Leo–Aquarius dates (Dec) | Fixed total |
|---|---|---|---:|
| Tropical | 21 | 14 | 2 |
| Lahiri | 7, 8, 21, 22 | 1, 14, 15, 16, 28 | 9 |

Tropical: December 14 structural-only via Jupiter; 21 fixed-only. Lahiri: December 1, 14–16, 28 structural-only via Jupiter; 7–8 cyclical-only; 21–22 fixed-only. Lahiri midpoint subset 15, 22, 28. No both-layer sessions in either frame; Saturn never occupies a fixed sign in either frame over this month. Consequently this is not a test of a full three-layer activation.

### Independent financial calendar and acquisition review

- [Copom meeting December 8–9](https://www.bcb.gov.br/detalhenoticia/20739/nota/https%3A/www3.bcb.gov.br/sgspub) and [FOMC December 8–9](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) are scheduled independently of the astrology. Track rate decisions, exact release times and next-session effects, not anticipated direction. [BC calendar](https://www.bcb.gov.br/acessoinformacao/calendariobc?agenda=Reuni%C3%B5es+do+Copom%2CRelat%C3%B3rio+de+Pol%C3%ADtica+Monet%C3%A1ria%2CAtas+e+Comunicados+do+Copom&tituloAgenda=Calend%C3%A1rio+do+Copom) lists December 15 minutes and December 17 monetary policy report. [BB IR calendar](https://ri.bb.com.br/servicos-para-investidores/calendario-de-eventos-de-ri/) lists December 9 New York Investor Day; exact substantive release times require review. [B3 expirations](https://www.b3.com.br/pt_br/solucoes/plataformas/puma-trading-system/para-participantes-e-traders/calendario-de-negociacao/vencimentos/calendario-de-vencimentos-de-contratos-financeiros/) list December 16 Ibovespa futures last trading day. Monitor credit disclosures, Brent, Petrobras distribution/capex announcements, broad index and holiday liquidity. No outcomes are asserted.
- [BCB SGS 1 USD/BRL](https://dadosabertos.bcb.gov.br/dataset/1-taxa-de-cambio---livre---dolar-americano-venda---diario) and [SGS 432 Selic target](https://dadosabertos.bcb.gov.br/dataset/432-taxa-de-juros---meta-selic-definida-pelo-copom) are documented ODbL candidate control sources. Respect release timestamps and vintages; next-day conservative availability when actual publication time unavailable, and for rate decisions use dated original communications. No control series acquired or aligned here.
- [B3 historical-data page](https://www.b3.com.br/main.jsp?doui_processActionId=setLocaleProcessAction&locale=pt_BR&lumA=1&lumII=2C9E0371634B781701634B7C27111B5F&lumPageId=8A6A8C244DE7C289014DE80C873C130E) explicitly prohibits automated collection. It also supplies unadjusted prices. [Dados B3 terms](https://dadosb3.com/termos?lang=pt) describe private analysis/backtesting with API key; no key, account purchase or redistribution authorized. [BB IR](https://ri.bb.com.br/servicos-para-investidores/historico-de-cotacoes/) manual export exists, but the complete adjusted pair plus benchmark and rights were not obtained. A plugin discovery query yielded no relevant market-price connection. Local network capability was not established (DNS probe timed out). Do not circumvent data terms or infer a dataset license from its availability. V1 real market replay remains not-evaluable.

### Prospective evaluation contract

Primary descriptive comparison: for each stock and both frames, report fixed vs nonfixed incidence of strict local adjusted-close peaks (five adjacent sessions each side; ties not peaks), and absolute close-to-close log return. Hypothesized direction higher on fixed dates; retain negative and null differences. No data-dependent exclusion or date shifting. Secondary: report group counts, signed returns, absolute index-excess returns and corresponding Ibovespa outcomes; evaluate structural/cyclical/midpoint categories descriptively only. The calendar is small, particularly tropical and subgroup exposures; do not infer statistical significance, causal relationships or predictive value. No strategy, sizing or trades. Maintain financial-event log independently, note changes/revisions and avoid post-hoc exclusions. If a schedule change invalidates the frozen dates, preserve original and publish a separate reconciliation; never rewrite the frozen artifact.

Use permitted daily adjusted BBAS3/PETR4 and consistently defined IBOV prices for every December session and exactly five actual adjacent trading sessions before and after. A review of split/dividend adjustments, scheduled close times, source rights and complete calendar is mandatory. January context is required for December peak labels; no result until these closes exist. The input manifest asserts that external review; software does not authenticate rights. `evaluate_december.py` computes all frozen comparisons, binds the calendar to its exact Git blob, rejects missing/duplicate/unexpected sessions, nonpositive/nonfinite prices, absent timestamp offsets, wrong December close time or unreviewed coverage. It reports hashes and evidence class; the input review and macro reconciliation remain human/agent responsibilities. Real-market result currently not-evaluable because the window is future and data unavailable. The historical v1 protocol is unchanged.

## Reproduction and verification

The supplied-coordinate audit is standard library only (Python 3.11+). Its inputs need timezone-aware ordered timestamps and columns timestamp,moon_tropical_deg,sun_tropical_deg,jupiter_tropical_deg,saturn_tropical_deg,moon_lahiri_deg,sun_lahiri_deg,jupiter_lahiri_deg,saturn_lahiri_deg. Geometry and session provenance must be established externally. Use it on permitted local CSV, not a scraped price source. Local reproduction method: use the v1 historical timestamps and December scheduled closes, convert to UT, calc_ut for four bodies with FLG_MOSEPH, add FLG_SIDEREAL and SIDM_LAHIRI for sidereal; check returned flags, write longitude index zero to nine decimals using UTF-8 CSV/CRLF. Only computed classifications and hashes published; local calculation script not bundled. No engine dependency was added to the portable skill.

```sh
python research/fixed-axis-resonance-v2/resonance.py --positions /private/historical-positions.csv --output /private/historical-audit.json
python research/fixed-axis-resonance-v2/evaluate_december.py --market /private/market.csv --manifest /private/manifest.json --calendar research/fixed-axis-resonance-v2/december-calendar.json --output /private/december-results.json
```

Market CSV: timestamp,BBAS3,PETR4,IBOV. Manifest JSON required nonempty keys market_source, price_policy, usage_rights, session_calendar, corporate_action_review, boolean coverage_reviewed true, data_class real or synthetic, reviewed_session_dates list of exactly 30 ordered ISO dates (five before, frozen twenty, five after). This requires externally reviewed actual adjacent sessions. Do not commit private data/results without rights. Windows may require the standard zoneinfo tzdata package.

Local assertions executed: exact sign boundaries, opposite-axis mapping, overlapping Jupiter/Saturn, nonfixed and fixed-only cases, invalid values, exhaustive category partition; audit computed both real astronomy samples. Synthetic evaluator fixture checked denominators (9 Lahiri, 2 tropical), strict peak behavior, empty subgroup, missing-row rejection and modified frozen-calendar rejection. Synthetic-only, no actual stock evaluation. Source blobs match local tested files: resonance.py `d0b11c28d4cf16af41ebcb117e31c2dffaee3bb9`; evaluate_december.py `e464366a581f7f9a5492d03ba3a3a2ccfcb60933`. 

## Portability reconciliation

[Hosted run 46500407034](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46500407034) after PR #2: both Linux probes and portable-skill job success, Windows Python 3.11 failed pinned math byte hash, 3.12 cancelled. Actual log expected `c3c02d0d8d59f6d6542c51c4ce9c20f8a5ea74c9`, observed `2086f781636b29e00ff4668988f9c0b970ad0d71`. Locally converted LF to CRLF: exact observed failing hash. A disposable Git repo cloned with core.autocrlf=true reproduced the failure; after adding `.gitattributes` with -text for the portable skill tree, fresh clone preserved all three pinned upstream hashes (math c3c02d0..., Hermetic license e3e88a2..., Aryaminus license 8e22c453...). Also preserve the frozen prospective research path's bytes. No pinned source, license or integrity test changed. This verifies the mechanism locally; hosted status must be reconciled separately.

## Next warranted action

Obtain permitted adjusted stock and benchmark data and review corporate actions and exchange calendars; run frozen v1 replay before choosing any more complex historical model. Evaluate December prospectively only after its context sessions are complete; retain negative results and compare independently recorded financial news. If evidence and sufficient independent regimes warrant it, extend the structural study across longer horizons with predefined interaction comparisons and a separate untouched window. No further optimization on the currently unavailable historical prices. 
