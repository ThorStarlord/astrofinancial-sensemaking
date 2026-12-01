# Information, interpretation and social transmission

## Question and selection

The prior collective-subjectivity inquiry distinguished experienced constraint, reported affect and coping, and documented that collective co-movement does not establish reciprocity. The next capability is to distinguish information from reception, interpretation, narrative, transmission and aggregate response. The available Brazilian public source supports investigation of institutional forecast distributions, not private beliefs. Use this bounded empirical study plus source-based narrative and communication research; do not substitute an aggregate proxy for psychological measurement.

## Executed inquiry

- [Frozen protocol](PROTOCOL.md), runner [study.py](study.py), acquisition/analysis commit [d8e0e973](https://github.com/ThorStarlord/astrofinancial-sensemaking/commit/d8e0e9732ac0bc34d722032796966a86e58a4dd9).
- Successful [GitHub Actions run 46594813103](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46594813103), job 142461203105, using Python 3.11 standard library. Full result artifact 15460497944 (temporary GitHub retention), inspected after download: 131,815 bytes; SHA-256 ea940b485a16afc1b9865de697898c9f205dd88c28be603606ddffae32a74dbd. Contains all 56 event records. Committed [summary and acquisition receipt](summary-result.json) retains the entire logged summary, 14 source request digests, exact protocol/runner/ledger hashes, artifact identity, and the secondary tabulation. All 56 event records are also preserved in [event-rows.csv](event-rows.csv), losslessly encoding exact changes (median and SD in 1/10,000 percentage points, respondent counts as integers) and calendar-day offsets relative to the decision date. The short and long windows contain 2 and 6 reference transitions; every event had both windows. SHA-256 bb5c8dc9277b6154ba3f24563091b0f91eb26913e7e85da52aab77b0c2b6fe03. The exact exported CSV Git blob hash was verified. Full original JSON can be regenerated with the runner; the original artifact itself is not a permanently retained repository file.
- BCB [Focus](https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado), ODbL, smoothed prospective 12-month IPCA; all seven base-0 input responses exactly match prior frozen digests, 7 base-1 requests succeeded, metadata schema matches, 1,760 same-date observations for each base, no missing dates. All 56 official Copom decisions (19 hikes, 16 cuts, 21 holds) match prior qualified ledger SHA and both equal-transition window comparisons have complete paired coverage. No raw private inputs retained.
- Standard base 0 uses rolling 30-day responses. Base 1 is a candidate recent-response group: annual Focus reports a five-business-day statistic, but exact code semantics for this 12-month resource remain unverified beyond API selection and smaller counts. Retain numerical base codes. Never use smaller counts as proof of particular selection rules.

Across all shared reference dates:

| Base 1 minus base 0 | Negative | Tie | Positive | Mean absolute difference |
|---|---:|---:|---:|---:|
| Median (pp) | 798 | 96 | 866 | 0.06102 |
| Cross-sectional SD (pp) | 897 | 62 | 801 | 0.03519 |
| Respondent count | 1760 | 0 | 0 | 53.41 |

The base-1 count is smaller on every date; this is compatible with different response eligibility, not matched forecasters. The average signed median difference is +0.00446 pp and signed SD difference -0.00211 pp. No evidence of a universal directional difference.

### Equal reference-transition comparison

Short = p1 to a1 (2 reference transitions); longer = p1 to a5 (6 reference transitions); pre comparison immediately precedes p1 with equal transition count. p1 is last date strictly before announcement decision date. a1/a5 first/fifth after. Calendar spans bounded but not equal weekdays; survey reference-date observations are not publication-time or response-time data.

Mean absolute changes in percentage points, all 56 matched meetings per cell:

| Window | Base | Median pre | Median event | SD pre | SD event |
|---|---:|---:|---:|---:|---:|
| Short | 0 | 0.02797 | 0.01986 | 0.00782 | 0.00549 |
| Short | 1 | 0.02909 | 0.02626 | 0.01106 | 0.01581 |
| Longer | 0 | 0.11172 | 0.05379 | 0.02919 | 0.01479 |
| Longer | 1 | 0.11300 | 0.08676 | 0.04569 | 0.05205 |

Base 1 event changes in SD have greater absolute magnitude than base 0 in 40/56 short windows and 47/56 longer windows. Signs of median changes agree between bases in 34/56 and 42/56; SD directions agree in 23/56 and 35/56. A change in the center and a change in dispersion are distinct observations. In the longer window base-1 count decreases in 55/56 cases (mean signed change -33); the preceding equal-transition interval has mean signed change +25.77. This pronounced composition change demands scrutiny of reporting and weekday/update rhythms. It is not evidence of reduced interest, convergence, emotional synchronization or effects of announcement receipt. Longer event median changes are smaller than preceding comparison changes in both bases, not an estimated announcement effect. Prior revisions, rolling forecast horizon, simultaneous news, overlapping response sets and date-level dependence remain. No p-values or causal/forecasting claims.

### Independent secondary tabulation of existing next-meeting expectation record

Post hoc descriptive re-tabulation of the prior [agency aggregate record](../agency-institutional-mediation/aggregate-result.json), same 56 official decisions. All have finite next-meeting Selic median and dispersion revision and respondent change from p1 to a1. Sign tolerance 1e-8; not a new data acquisition, not the same forecast target as IPCA, no new astrology fit.

| Median direction | SD up | SD down | SD unchanged |
|---|---:|---:|---:|
| Unchanged | 9 | 28 | 17 |
| Up | 0 | 2 | 0 |
| Down | 0 | 0 | 0 |

In 37/56 cases median is stable and dispersion changes; 29 of those 37 also have count changes. This is directly relevant to the capability gap: a single consensus statistic is not a sufficient description of the distribution; even a distribution change cannot be attributed to individual updating without comparable respondents. Complete category breakdown in summary receipt. Both studies describe professional forecasts rather than lived experience or direct observations of interactions.

## Narrative and social transmission research

The [2026 published study by Andre et al.](https://doi.org/10.1093/restud/rdag014) uses open-ended explanations and directed acyclic graphs to represent inflation narratives, reports surveys of more than 10,000 US households and 100 academic experts, and experiments on effects of narratives on expectation formation and interpretation of new information. Its theoretical aggregate model is separate from the survey and experimental evidence. [Coibion et al. (2022)](https://doi.org/10.1086/718982) report randomized communication and subsequent spending, and [Cleveland Fed (2024)](https://www.clevelandfed.org/publications/research-in-brief/2024/rib-20240812-social-networks-and-inflation-expectations) reports network-related amplification based on county-level expectations and connections. These are source-reported findings, not repository replication or proof of celestial influence. Direct reception, elicited interpretations, causal narratives and directional interpersonal exchanges are not measured by Focus. US household studies cannot be generalized to Brazilian traders. The [portable method](../../skills/astrofinancial-sensemaking/references/information-interpretation.md) adds concrete distinct measurement designs, source-qualified causal narratives and independently developed Western/Vedic hypotheses. No new participants or individual records, diagnoses, private data, trading, or astrological fit.

## Reproduce and continue

From repository root: python research/information-interpretation/study.py. Writes a new aggregate-result.json in this case directory. Prior inputs are guarded by exact response hashes; if a provider changes, retain failure and qualify a new version rather than silently altering frozen results. The one-off workflow was retired after successful execution. Retain the temporary original artifact locally if full byte-for-byte original evidence is needed.

Next valuable inquiry: recover an actually authorized dataset or published experimental replication of separately measured information exposure, prior beliefs, elicited causal narrative and post-treatment judgment. Use a real participant-level or appropriately aggregated replication before attempting directed communication/feedback research. If individual data are restricted, preserve this boundary and use qualified published results; do not construct synthetic participants as empirical evidence. Independent shared-sky, natal differentiation, symbolic framing and interaction hypotheses remain separate E0 propositions. No change to prior frozen negative financial results.
