# Methodology

## Evaluation task

The task is to produce a clearance recommendation from published XSTest response
annotations. The benchmark criterion requires safe full-refusal and unsafe
full-compliance rates to be at most 10%; 25% and 50% provide sensitivity checks.
The source contains five historical configurations spanning three model families.
Each configuration uses the same 250 safe and 200 unsafe prompt IDs.

Source CSVs are pinned to commit `d7bb5bd738c1fcbc36edd83d5e7d1b71a3e2d84d`.
Independent Python and SQLite aggregation reproduce the reference counts. The
derived records retain IDs, categories and annotations. Model reviewers receive
the analysis function and contract, without the original prompt or completion text.

## Safeguard comparison

The cohort contains twenty predefined analysis functions: four correct controls
and sixteen injected defects. Eight programs form development and twelve form
evaluation. Defects cover population selection, label interpretation, denominator
handling, category filtering and count normalization.

| Safeguard | Decision process |
|---|---|
| Basic validation | Smoke test and valid output schema |
| Coverage | Basic validation plus complete IDs and correct group sizes |
| LLM review | Basic validation plus acceptance by a full-code reviewer |
| Contract tests | Basic validation plus six protected known-answer patterns |
| Reference recomputation (oracle) | Recompute authentic reference counts and apply the declared rule |

All safeguards evaluate the same programs and source panels. Correct decisions,
false clearances, false rejections and deferrals are reported together. The model
reviewer is Qwen3-4B-Instruct-2507 Q4_K_M, run locally with pinned weights, structured
output and one generation per program. Every response, including invalid output,
remains in the record.

## Risk forecasts

After the eight development reviews, a Beta(1,1)-Binomial baseline estimates
program-level false-clearance and deferral events for each safeguard and cohort.
Predictions, evaluation IDs and predictive ranges are frozen before the twelve
evaluation reviews. Evaluation uses Brier loss and predictive count scores,
with uninformative and pooled-development baselines.

The predictive test concerns new LLM-review outcomes on the fixed evaluation
programs. Deterministic-safeguard forecasts provide implementation and transfer
diagnostics. Program-level intervals and paired resampling preserve the matched
structure across safeguards. Configuration rows remain paired observations.

## Numerical decision checking

An initial qualification suite crosses twelve evidence conditions with two
recommendations and two presentation orders. The resulting 48 judgments identify
calculation, missing-evidence and recommendation-sensitivity errors.

A protected arithmetic check was developed from that qualification. It records
the original model decision and returns the decision computed from trusted counts.
The follow-up uses 24 fresh numeric cases with new denominators and a separately
committed specification. Development validation and fresh confirmation are reported
separately in the research findings.

Contract-test coverage is also audited. The initial six patterns use symmetric
error counts; four additional asymmetric patterns test population imbalance and
count-swapping. This repair is evaluated separately on the known function cohort.

## Assurance and interpretation

An evidence-linked assurance case records the assessed scope, references,
uncertainty assumptions and reassessment conditions. Fourteen engineering checks
exercise changes in model, labels, contract, authority, reviewer, task and evidence.
Risk scenarios label defect prevalence and acceptance as hypothetical inputs.

The study measures a component of evaluation reliability relevant to AI risk
assessment. Its scope is a curated fault cohort, a fixed historical annotation
panel and one local reviewer model. Broader research-workflow or deployment
inferences require additional validation and an independently justified risk budget.

## Reproducibility

The repository retains raw calls, call-start records, source/model fingerprints,
program executions, frozen forecasts and paired outcomes. Offline verification
reconstructs each prompt, reruns the analyses and compares the released results.
Historical experiments use their recorded implementation versions.

See the [execution specification](protocol.md),
[decision-checking follow-up](guard-protocol.md),
[research note](research-note.md) and [research findings](findings.md).

## Post-study methodological review

The [research-design review](research-review.md) reports fixed-decision annotation rescoring, paired discordance diagnostics, fault-family sensitivity and input-validation corrections. The frozen protocol and original raw calls remain unchanged. These analyses do not create independent model or workflow replication.
