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
