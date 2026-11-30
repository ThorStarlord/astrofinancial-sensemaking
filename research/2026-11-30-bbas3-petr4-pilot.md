# Bounded cross-market pilot: BBAS3 / PETR4

**Record:** BR-2026-11-01 · **As of:** 2026-11-30 (America/Sao_Paulo; exact retrieval timestamp not recorded) · **Status:** completed bounded workflow; real predictive study not evaluable.

## Scope and provenance

B3 ordinary shares BBAS3 and preferred shares PETR4, BRL; 2026-11-03 through 2026-11-27; next completed session after the first market close following a USNO primary phase. Retrospective discovery only: market snippets were visible during source discovery, before the design was frozen. No preregistration, out-of-sample real-market evaluation, full chart, or trading advice.

GitHub returned an empty repository (size 0; tree endpoint 409). This pilot uses the installed Astrofinancial Sensemaking v0.2.0 implementation, not a repository checkout. The local skill tree fingerprint (32 files, excluding __pycache__; SHA-256 of each sorted relative POSIX path, NUL separator, then binary SHA-256 of file bytes, concatenated) is 61e0de5b65c6c023d5fa61d51a86fc21699c06ed41f7ec7637230e2998b40e99. The engine is not copied into this initial pilot record.

Local Python, NumPy and exchange_calendars available; network DNS failed for JPL, PyPI and GitHub; Skyfield, jplephem and a local JPL kernel were unavailable. B3 explicitly restricts automated historical-data collection ([terms on historical quotes](https://www.b3.com.br/main.jsp?doui_processActionId=setLocaleProcessAction&locale=pt_BR&lumA=1&lumII=2C9E0371634B781701634B7C27111B5F&lumPageId=8A6A8C244DE7C289014DE80C873C130E)); Investing.com also restricts extraction/reuse ([terms](https://cdn.investing.com/about-us/terms_and_conditions_br.html)). Neither historical price series was acquired for research or republished. The limited observations below are isolated facts cited from dated financial commentary, not a licensed session dataset; price adjustment and total-return policy not independently qualified.

## 1. Independent financial branch

- BBAS3: Banco do Brasil published its 3Q26 result after the November 11 close. Contemporary reporting associates the earnings disappointment with deterioration in agricultural credit, higher provisions and reduced guidance. On November 12 the ordinary shares closed down 8.35%. [BB investor relations](https://ri.bb.com.br/informacoes-financeiras/central-de-resultados/) · [XP, November 11, updated November 13](https://conteudos.xpi.com.br/acoes/relatorios/banco-do-brasil-bbas3-recuperacao-adiada-diante-da-intensificacao-das-pressoes-de-credito/) · [UOL, November 12 close](https://economia.uol.com.br/cotacoes/noticias/redacao/2026/11/12/banco-do-brasil-tomba-11-apos-decepcao-com-balanco-do-3t26.ghtm).
- PETR4: Petrobras announced net income of approximately BRL 39.8 billion and record production on November 10. Despite strong operations, earnings missed analyst expectations; financial commentary attributed the following day's 3.11% decline in PETR4 to disappointment over distributions and higher planned capex. [Petrobras, November 10](https://agencia.petrobras.com.br/w/negocio/petrobras-registra-lucro-l%C3%ADquido-de-r-39-8-bilh%C3%B5es-no-terceiro-trimestre-de-2026) · [Reuters, November 10](https://economia.uol.com.br/noticias/reuters/2026/11/10/petrobras-tem-lucro-de-r3975-bi-no-3-tri.htm) · [InfoMoney, November 11](https://www.infomoney.com.br/mercados/petrobras-petr3-petr4-desempenho-acoes-resultados-3t26-proventos-novas-projecoes/).
- Ordinary alternative explanations: Ibovespa risk regime, BRL/USD, rates, policy and disclosure dates; agricultural credit and provision changes for BBAS3; Brent, production, capex and dividend expectations for PETR4. These are candidates, not quantified causal attributions.

## 2. Shared astronomical observations and independent symbolic branches

[USNO primary phases, 2026](https://aa.usno.navy.mil/calculated/moon/phases?year=2026) supplies rounded UT phase times. Local BVMF calendar returned 18 sessions in the selected range and 21:00 UTC closes on the six selected sessions. Calendar package checked; official exchange close-time and full dataset coverage not independently certified. All three events precede the scheduled close on their dates.

| UT date/time | Western geometry | Vedic instantaneous tithi at/just after ideal crossing | Outcome session |
|---|---|---|---|
| 2026-11-09 07:02 | New Moon, 0 degrees | Amavasya ends; Shukla Pratipada begins (1) | Nov 10 |
| 2026-11-17 11:48 | First quarter, 90 degrees | Shukla Ashtami (8, 84–96 degrees) | Nov 18 |
| 2026-11-24 14:53 | Full Moon, 180 degrees | Purnima ends; Krishna Pratipada begins (16) | Nov 25 |

Rounded event times are not exact tithi boundary classifications. These are classifications of ideal elongation, not market-close tithi, sunrise Panchanga, verified sidereal sign, Nakshatra or corporate natal chart.

Western: contemporary [Cafe Astrology phase interpretation](https://cafeastrology.com/timingwiththemoon.html) associates the new Moon with initiation, first quarter with confronting obstacles and full Moon with revelation/completion. A candidate financial mapping might be changes in uncertainty or volatility; the source does not establish market direction. The pinned Aryaminus interpretive pages could not be retrieved directly in this run.

Vedic: the [instantaneous Tithi convention](https://www.astrofinance.in/en/how-tithi-is-calculated/) divides forward Sun–Moon elongation into 12-degree intervals; wax/waning fortnights are distinct. [AstroFusion's contemporary traditional summary](https://learning.astro-fusion.com/en/pages/tithi) associates the waxing fortnight with growth-oriented activity and the waning fortnight with reflective practices. This does not imply bullish/bearish equity returns. No Lahiri-dependent classifications, graha drishti, houses or dashas were produced. Both branches represent the same lunar geometry and are not independent confirmations.

## 3. Real-market descriptive observation (not a fitted study)

Three shared phase dates, six asset-day observations, three benchmark days. Reported daily percentage moves, not total returns or independently verified adjusted-price returns. No full period sample or non-event baseline.

| Outcome session | BBAS3 | PETR4 | Ibovespa | BBAS3 minus index (pp) | PETR4 minus index (pp) |
|---|---:|---:|---:|---:|---:|
| Nov 10 | +0.47% | -0.53% | -0.52% | +0.99 | -0.01 |
| Nov 18 | -3.42% | -1.84% | -1.34% | -2.08 | -0.50 |
| Nov 25 | +3.60% | +2.00% | +1.58% | +2.02 | +0.42 |

Sources: [Remessa Online, BBAS3 November 10 fact](https://www.remessaonline.com.br/blog/bbas3-acoes-banco-do-brasil/) · [Broadcast/InvesTalk November 10](https://investalk.bb.com.br/noticias/mercado/mercado-agora-10-11-26) · [November 18](https://investalk.bb.com.br/noticias/mercado/mercado-agora-18-11-26) · [November 25](https://investalk.bb.com.br/noticias/mercado/mercado-agora-25-11-26). November 10 commodity weakness and US inflation; November 18 broad sell-off and lower oil; November 25 broader rebound. The first pair diverged, the next two moved together and in the same direction as the index. PETR4 matched the index direction on all three; BBAS3 twice. Excess moves are simple differences, not risk-adjusted alpha. No replication from correlated stocks, no phase effect or statistical inference, no direction was specified before viewing the data.

## 4. Executed software and astronomy probes

From the installed skill root, ran both `python scripts/run_research.py demo --scenario null --output null.json` and the corresponding `--scenario positive`. Both completed with evidence_status software-probe-only, 2,606 generated sessions, 2,585 usable, 1,808 training, one purge, 776 holdout. F = price/calendar financial baseline; FWV adds Western phase and Vedic tithi representations. Improvement = (MSE_F - MSE_FWV)/MSE_F.

| Scenario | Return improvement | Absolute return improvement |
|---|---:|---:|
| No deliberately injected lunar signal | -1.5818% | -1.9352% |
| Injected prior-session lunar sine signal | +16.9632% | +0.7200% |

Return MSE F/FWV: null 0.000123518539899085 / 0.0001254722990411026; positive 0.00015137333811999606 / 0.00012569561240804007. Paired 97.5% exploratory loss-difference intervals: null [-4.15050e-6, 1.40758e-7]; positive [1.68891e-5, 3.49939e-5]. Both absolute-return intervals include zero. Synthetic only, not stock evidence. Demo output SHA-256: null c2a85cc2b242417b9fa595cfcb07f5e4a497a484e228911d3736df8d1d2aeb3a; positive 2a318af293a1bd5c6a468b0a418ecc31a533dd9d7c15ffd180c1d5f577da2a05. Full generated files were not uploaded.

Ran `python scripts/run_research.py qualify-lunar --reference usno-november.json --output lunar.json` against three USNO UT reference events (exact input follows in compact form):

```json
{"reference_current":["https://aa.usno.navy.mil/calculated/moon/phases?year=2026"],"recent":[{"reference_utc":"2026-11-09T07:02:00Z","phase_deg":0},{"reference_utc":"2026-11-17T11:48:00Z","phase_deg":90},{"reference_utc":"2026-11-24T14:53:00Z","phase_deg":180}]}
```

Input SHA-256 3fad16ff4cd38e83f62c66545fc6d9a9bc5360839a7d76745103eddc586cc8cc (UTF-8 with final LF). Approximate Aryaminus analytic timing error (estimated minus USNO minutes): -0.1250, +1.2110, +9.4817. MAE 3.6059 minutes; maximum 9.4817 minutes; 3/3 within 15 minutes. Searches within +/- six hours of reference; not independent event discovery, precision ephemeris qualification or validation of apparent longitudes. **Defect found:** output scope string hard-codes 2024 even when given 2026 rows. Actual scope is the three 2026 rows. Do not use that incorrect label or the approximate engine as a precise-coordinate fallback. No engine code changed.

## 5. Research record and next inquiry

- Real stock evidence status: **not-evaluable for incremental prediction**. The exploratory observations are descriptive context, not E3+ evidence. No stock model was fitted; the selected 18-session range is far below the engine's 240 eligible-session floor, and permitted daily price/ephemeris inputs are absent.
- Proposed H1 (not preregistered): adding phase sine/cosine and instantaneous tithi features may reduce next-session absolute log-return holdout MSE versus the same conventional baseline. Null: no incremental improvement. Secondary endpoint: signed return. Use separately evaluated BBAS3/PETR4; shared dates imply dependence.
- Next bounded study: 2024–2025, subject to permitted adjusted price data and corporate-action audit, verified BVMF session calendar, qualified apparent Sun/Moon coordinates at close, a fixed 70/30 chronological split with purge, price/calendar and release-time Ibovespa/FX/Brent/credit and earnings controls as available; compare F vs FWV. Freeze split, endpoints, thresholds and multiple-testing family before viewing held-out data. Record the source rights, hashes, missing controls and negative results. Do not imply confirmation from the exploratory pilot.
- Lessons: the skill can degrade gracefully into a qualitative financial/event review, execute offline controls, and expose a concrete provenance-label bug. It cannot yet establish a lunar trading signal for either stock or a general-purpose financial data connection.
