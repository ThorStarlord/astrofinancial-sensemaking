# Experimental belief formation and cognitive mediation

Question: does the same information produce different target-specific economic judgments when the assigned causal narrative changes?

## Sources, scope and execution

Andre, Haaland, Roth, Wiederholt and Wohlfart, *Narratives about the Macroeconomy*, [article](https://doi.org/10.1093/restud/rdag014), [replication archive](https://doi.org/10.5281/zenodo.15311300), CC BY 4.0 as listed on Zenodo. No respondent records retained or published; only independently calculated aggregate statistics and source identifiers. The archive was downloaded in hosted Actions and verified against the published MD5. The SHA-256, data member checksums and outcome labels appear in [factorial-result.json](factorial-result.json). No authors' code was executed. See [protocol](PROTOCOL.md), [amendment](FOLLOWUP.md), [source probe](probe.py), [study](study.py), and [follow-up analysis](followup.py).

- [Archive probe](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46597323773): success.
- [Initial analysis](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46597549802): factorial success; narrative branch returned not_evaluable because the confidence score is constructed in Table 4, not present as a source column.
- [Source-qualified follow-up](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46601150608): separate follow-up using the documented confidence transformation and Table 8 attention outcomes. The final result is retained below.

## Actual factorial findings

All 977 processed records have the two outcomes and assigned treatment. Independent unadjusted mean contrasts, percentage points, and approximate normal intervals calculated from cell sample variances. Narrative-specific high-minus-low information effects:

| Outcome | Spending narrative (498) | Energy narrative (479) | Difference of contrasts |
|---|---:|---:|---:|
| Expected spending growth | 4.824 [3.559, 6.089] | 6.800 [4.385, 9.216] | -1.976 [-4.703, 0.750] |
| Expected inflation | 1.821 [1.263, 2.380] | 0.283 [-0.250, 0.816] | 1.538 [0.766, 2.311] |

Four cells: spending high 247, spending low 251, energy high 237, energy low 242. The inflation result shows differentiated assignment effects in the processed sample. The spending response is large under both narratives; its interaction interval includes zero. The corresponding author-adjusted Table 6 results are directionally concordant but have different estimands. This is same-data reanalysis, not independent replication, and the processed sample does not itself establish recruitment-level balance, no spillovers, a pre-treatment belief or a causal mediation pathway. Intervals are approximate and unadjusted for multiplicity. No astrological test, participant profiling or financial action was performed.

## Attention experiment: actual unadjusted contrasts

[Successful follow-up run](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46601378168) and [aggregate receipt](followup-attempt.json). The author Table 8 processed attention data contain 1,126 records, 569 baseline and 557 primed, with no missing selected outcomes. The government-spending narrative code is observed in 15.99% of baseline and 25.13% of primed responses: difference +9.14 percentage points (approximate 95% interval +4.44 to +13.84). Mean expected inflation is 6.654% versus 7.113%: difference +0.459 pp (approximate interval +0.110 to +0.808). These are unadjusted contrasts of the processed sample, not a reproduction of the author-controlled regression. Cue assignment does not measure attention itself or establish that adopting the narrative mediates the forecast response. Table 4's actual baseline label was verified, but its initial guard rejected the label; a narrow correction preserves the source code and does not change estimands.

## Narrative follow-up: completed analysis

[Final successful run 46601613233](https://github.com/ThorStarlord/astrofinancial-sensemaking/actions/runs/46601613233) and [retained aggregate result](followup-result.json). All 2,397 records have a first-wave forecast, and 1,329 have a follow-up forecast: baseline 428/817, energy 438/779, pent-up demand 463/801. The initial missing-derived-column failure, serialization failure and baseline label mismatch are preserved in earlier receipts and history. The final analysis applies Table 4's source-defined confidence standardization to the 428 completed baseline responses (mean 4.03738, sample SD 1.29257).

| Arm minus baseline | First-wave inflation (pp) | Follow-up inflation (pp) | Follow-up confidence (SD units) |
|---|---:|---:|---:|
| Energy | -0.033 [-0.335, 0.270] | -0.068 [-0.438, 0.302] | +0.139 [0.011, 0.266] |
| Pent-up demand | -0.672 [-0.964, -0.380] | -0.569 [-0.919, -0.220] | +0.320 [0.197, 0.444] |

Intervals are approximate unadjusted independent-cell normal intervals, not multiplicity-adjusted. Follow-up energy narrative coding increases by 29.05 percentage points in the energy arm and pent-up-demand coding by 37.59 pp in the corresponding arm. Paired descriptive mean revisions among observed follow-up respondents: baseline -0.1023 pp, energy -0.1037 pp, pent-up demand +0.0523 pp. Neither selected follow-up contrasts nor paired changes identify a persistence effect in the initial population; retention rates differ, and first-wave observations are already post-treatment. Confidence in understanding inflation is not uncertainty about a point forecast. All ten narrative contrasts independently recomputed from retained group statistics. The separate attention contrasts recur unchanged. No actual behavior, astrology, or latent mediation effect measured.

## Research reconciliation

The existing aggregate expectation work cannot identify why different actors form different judgments. This experiment distinguishes response to information from its narrative-dependent downstream implications. The evidence supports retaining separate entities for prior belief, attention cue, assigned/adopted narrative, target-specific expectations, confidence, revision and choice. See the [portable method](../../skills/astrofinancial-sensemaking/references/cognitive-mediation.md). Do not transfer this experiment's effects to Brazilian investors or use its outcomes to choose astrological features.

The next responsibility is actual judgment-to-action research: qualify a public licensed dataset with observed choices or spending, information/expectations, time and opportunity constraints. Compare behavior and belief assignment effects, preserve selection and identification limits, and distinguish intended from actual action. No recruitment or new astrological fit on spent samples.

## Reproduction

From this directory use Python 3.11 and pandas 2.2.3 with network access to the licensed archive: run probe.py, study.py, and followup.py separately. The follow-up retains initial failure rather than rewriting study.py. Dependencies are research-only, not required by the skill.
