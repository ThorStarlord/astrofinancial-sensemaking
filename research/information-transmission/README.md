# Dated inflation information and fixed-horizon forecast updating

## Decision and executed inquiry

Complement the concurrent [information-interpretation study](../information-interpretation/README.md), which compares calculation bases and matched windows at 56 Copom decisions. This distinct inquiry follows ten 2026 IPCA releases with fixed monthly targets, statistical corrections and separately observed exchange rates. It is not a replication of the Copom analysis or a test of interpersonal communication. The [frozen protocol](PROTOCOL.md) and [runner](study.py) were committed at [37b3fba5a2dd852f9f028226f727a3cb8b1756c6](https://github.com/ThorStarlord/astrofinancial-sensemaking/tree/37b3fba5a2dd852f9f028226f727a3cb8b1756c6/research/information-transmission) before monthly forecast and FX retrieval. Releases were already publicly known; this is retrospective descriptive research, not confirmatory preregistration. [Actual hosted execution](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46595084837/job/142462072228) succeeded. The [aggregate receipt](aggregate-result.json) preserves exact source URLs, schema, hashes, ten event rows, snapshots, summaries and correction-excluded observations. No raw source panels or participant records published.

Sources: [IBGE release calendar](https://www.ibge.gov.br/calendario/conjunturais.html); [BCB Focus](https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado) (ODbL), monthly IPCA/baseCalculo=0; SGS 433 and SGS 1. Four Focus requests returned HTTP 200 and 745, 568, 412, 151 unique date/horizon observations, 1,876 total, no unavailable selected statistics. Ten realized monthly IPCA observations (September 0.82%, October 0.14%, matching the [IBGE headline witnesses](https://www.ibge.gov.br/indicadores/indices-precos/ipca.html)); 227 FX reference dates. All selected event snapshots available. The realized series is the current historical vintage, not authenticated original release values. Focus reference dates are not individual submission, receipt or public publication times; weekly public reporting is a separate clock.

## Observed results

Near = release calendar month; far = two months after release calendar month. Each fixed target is followed from fifth/last strictly prior FX reference dates b5/b1 to first/fifth strictly later reference dates a1/a5. The event day is excluded. Unequal interval lengths prevent comparing these changes as estimates of announcement effects. The concurrent Copom inquiry provides a useful equal-transition design for future work.

| Mean absolute median change (pp) | Near, all 10 | Far, all 10 | Near, excluding 2 correction-related events | Far, excluding 2 |
|---|---:|---:|---:|---:|
| b1 − b5 | 0.00600 | 0.00443 | 0.00500 | 0.004625 |
| a1 − b1 | 0.01395 | 0.01483 | 0.0124375 | 0.01400 |
| a5 − b1 | 0.03100 | 0.02008 | 0.03625 | 0.020125 |

Nine releases have nonzero current-vintage same-target actual-minus-prior-median discrepancies. Through a5, near median change agrees with discrepancy sign in 5 cases, opposes in 2, ties in 2; far in 2, 6, 1. Zero-discrepancy event has a negative near revision and unchanged far. Four near and two far medians are unchanged at a1, out of ten. Mean signed dispersion change a5: near −0.00548pp, far −0.00302pp. Respondent-count rise/fall/unchanged at a5: near 2/5/3, far 4/5/1. A changed aggregate is not a linked individual update; unchanged median does not establish unchanged beliefs.

| IPCA reference month | Release | IPCA current vintage (%) | Actual minus prior median (pp) | Near median a5 change (pp) | Far median a5 change (pp) |
|---|---|---:|---:|---:|---:|
| 2026-01 | 2026-02-10 | 0.33 | 0.0000 | -0.0100 | 0.0000 |
| 2026-02 | 2026-03-12 | 0.70 | 0.2000 | 0.0100 | 0.0300 |
| 2026-03 | 2026-04-10 | 0.88 | 0.2800 | 0.1604 | 0.0260 |
| 2026-04 | 2026-05-12 | 0.67 | -0.0100 | 0.0196 | 0.0000 |
| 2026-05 | 2026-06-12 | 0.58 | 0.0900 | 0.0200 | -0.0300 |
| 2026-06 | 2026-07-10 | 0.16 | -0.1600 | -0.0400 | 0.0300 |
| 2026-07 | 2026-08-11 | 0.07 | 0.0100 | 0.0000 | -0.0098 |
| 2026-08 | 2026-09-11 | -0.32 | -0.0900 | -0.0200 | 0.0300 |
| 2026-09 | 2026-10-09 | 0.82 | 0.2200 | 0.0000 | -0.0100 |
| 2026-10 | 2026-11-12 | 0.14 | -0.1240 | 0.0300 | 0.0350 |

The March reference-month release on April 10 (+0.28pp discrepancy) accompanies +0.1604pp April and +0.026pp June forecast revisions. On September 11 the August release accompanies −0.02pp September and +0.03pp November revisions. IBGE's [correction notice](https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-ipca.html) records the July transport-app subitem error corrected through August. Both correction-related events remain in the full sample; the declared separate sensitivity excludes them. On October 9, the near October median remains unchanged, far December median falls 0.01pp and both selected respondent counts fall by 30. This does not identify specific departures or infer reduced interest. On November 12 October's actual falls below the prior median by 0.124pp while both later forecast medians rise. Ordinary horizon-specific fundamentals, common or additional information, forecast composition and timing remain plausible alternatives.

FX mean log change b1–a1 is +0.238326% across ten events, +0.000223% excluding the correction-related pair; b1–a5 means +1.227144% and +1.168124%. Broad reference-rate windows are not intraday announcement returns. Neither causality nor expectation-to-price transmission is identified. No stock data, matched individual trajectories, network or action observations, regression, inferential test or astrological fit.

## Method and next decision

The portable [information and interpretation method](../../skills/astrofinancial-sensemaking/references/information-interpretation.md) now adds fixed-target release comparisons, vintage qualification and correction handling to the concurrent calculation-base and narrative research. Preserve independent conventional, Western and Vedic hypotheses. Separate symbolic propositions about persistence or revision of appraisal from actual measured beliefs. No new astronomical configuration is fitted to these outcomes, and no conclusion about financial forecasting validity.

Prior negative financial and expectation results remain intact. The next warranted responsibility is **observable information-to-action research**: recover an authorized published experimental dataset or replication with separately measured/assigned message exposure, prior belief, elicited narrative, later judgment and, if present, actual action. Use it to discriminate common-information updating, differential interpretation, composition and actual interaction; do not pretend that aggregate disagreement identifies social propagation. If access is restricted, use qualified reported results and state the evidence ceiling. Independent astrology designs need separate verified response clocks, ordinary controls, consent where appropriate and independent evaluation periods. No new participants, personal data, real-money inducement or required runtime.

Reproduce from repository root using Python 3.11+: `python research/information-transmission/study.py`. Check retained source digests before claiming exact reproduction. Research workflow stays in branch history, not recurring canonical CI. Existing frozen protocols, prior research and prospective records preserved.
