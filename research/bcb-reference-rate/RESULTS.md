# Executed BCB reference-rate inquiry

[Specification and runner were frozen before retrieval](https://github.com/ThorStarlord/astrofinancial-sensemaking/tree/129bacf772ec3862fe1b8f7b8403a93ace9834ee/research/bcb-reference-rate). The [actual successful hosted job](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46513855979/job/142184043108) emitted the retained [aggregate receipt](aggregate-result.json). Both official BCB API calls returned 200; 2,510 dated BRL/USD selling reference rates from 2016-01-04 to 2025-12-31, 1,479 training targets, five purged, 1,000 holdout targets (2022-01-03 to 2025-12-23), 64 strict peaks. Original data attribution: Banco Central do Brasil, SGS series 1, ODbL. No raw database published. Coverage checks are bounded sanity screens rather than a certified FX holiday calendar.

| Outcome and frame | Fixed exposure mean | Other exposure mean | Relative out-of-sample loss reduction |
|---|---:|---:|---:|
| Strict peak, tropical | 4.5732% (15/328) | 7.2917% (49/672) | +0.008605% |
| Strict peak, Lahiri | 6.8452% (23/336) | 6.1747% (41/664) | +0.063585% |
| Absolute log rate change, tropical | 0.590964% | 0.585975% | +0.048790% |
| Absolute log rate change, Lahiri | 0.603758% | 0.579441% | +0.029626% |

All four paired block intervals included zero; none met the predeclared 5% loss reduction threshold. The peak direction differs between the zodiac conventions. This is no demonstrated incremental value under the declared narrow model, not proof of absence or a general conclusion about astrology. The reference rate is not an executable market close. The target-date sky is a retrospective calendar-date reference at 15:00 UTC, not the fixing or release time. No external macro controls or real-time vintage archive; no strategy or equity prediction.

The actual tropical Sun/Moon cross-check across all 2,510 dates compared 5,020 positions from two separately implemented engines (Moshier and pinned Astronomy Engine). All within 60 arcseconds, maximum 5.083209 arcseconds, no sign disagreement. This is inter-engine evidence, not a new JPL comparison or independent Lahiri validation. One tropical and two Lahiri holdout lunar positions within 60 arcseconds of sign boundaries were retained. No retrospective threshold or feature selection.

## Reconcile the concurrent index experiment

The separate [Ibovespa index-only comparison](../ibov-fixed-axis-control/README.md) obtained 501 exact frozen sessions from Ipeadata, with five reviewed non-session extras excluded before fitting and two year-end reference checks. Its four comparisons also failed the 5% criterion and all intervals spanned zero. The studies use different outcome series, timing conventions, sample sizes and model details; do not pool their losses or count them as independent replications. The index outcome includes focal companies. Both provide negative evidence about their respective generic fixed-sign hypotheses, not an issuer-specific verdict.

The original frozen BBAS3/PETR4 protocol is still not evaluable without qualified adjusted equity histories, even though the true index input now has an exercised acquisition route. No change to either frozen study or December calendar. No paid inference service or independent fresh-agent execution was authorized or available; the existing beneficiary comparison remains prepared, not executed. These results qualify actual research operation, not skill advantage over an unaided agent.

## Reuse

On an authorized network-enabled host, use Python 3.12, NumPy 2.3.5, separately installed permitted Swiss Ephemeris 2.10.03 and Astronomy Engine at 865d3da7d8112bbc7911238052c6af4aaf877181. Set PYTHONPATH to the pinned skill scripts and Astronomy Engine Python source and run `python research/bcb-reference-rate/study.py`. The runner deliberately uses the documented BCB endpoint with two bounded date queries. Compare response hashes to the receipt before asserting exact replay. The temporary workflow is retained at the frozen source revision; not added to recurring canonical CI.
