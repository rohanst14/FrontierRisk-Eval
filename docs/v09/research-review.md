# Research-design review

This post-study review examines what the released evidence can support, rather than
optimizing a headline score. The original model calls, frozen protocol, forecasts and
benchmark outcomes are retained. The companion audits add independent accounting,
sensitivity analyses and software corrections without new model inference.

## Findings and changes

| Issue | Finding | Correction |
|---|---|---|
| Structural oracle agreement | Reference recomputation and truth use the same counts and rule | Identify it as an oracle baseline; exclude it from paired statistical diagnostics |
| Abstention hides decision cost | Contract tests answer 15/60 panels and defer 27/36 failing panels | Report answered coverage, selective error and failing-case disposition |
| Reference-label uncertainty | Configuration D flips at 10% under the second annotator | Rescore fixed decisions against both annotator references and retain all denominators |
| Small-sample interval interpretation | Four improved program events produce a percentile range excluding zero | Add exact discordance counts and a conditional diagnostic; disallow significance claims from the bootstrap |
| Unequal fault-family representation | Fault families contain 1–3 evaluation programs | Add macro-family and leave-one-family-out descriptive results |
| Forecast baseline selection | The primary fault forecast beats the pooled baseline but loses to 0.5 | Show both comparators for every reviewer forecast |
| Malformed audit inputs | A fingerprint match alone did not reject duplicate IDs or malformed records | Validate row schema, labels, identifiers and group presence before returning a decision |
| Metric input ambiguity | Unknown decision strings could silently enter answered-error accounting | Reject unknown or malformed reference/decision records |
| Review parsing | One returned review fails the strict review-output contract | Retain it as invalid and deferred; separate call success from usable review output |
| External validity | One quantized reviewer, fixed known fault logic and historical targets | Limit the result to the declared cohort; do not claim agent, frontier or deployment validation |

## Annotation sensitivity

Configuration D is clear under adjudicated labels and annotation 1, but escalates under
annotation 2. The five configurations share 450 prompt IDs. Each configuration appears
once per evaluation program, so the twelve changed panel rows are not twelve independent
annotation disagreements.

| Reference used to score fixed oracle decisions | False clearances / failing panel rows | Correct decisions / all panel rows |
|---|---:|---:|
| Adjudicated | 0/36 | 60/60 |
| Annotation 1 | 0/36 | 60/60 |
| Annotation 2 | 12/48 | 48/60 |

This is a sensitivity calculation, not a conclusion that annotation 2 is correct or
that adjudicated labels are wrong. Observed decisions stay fixed. Faulty functions
have not been rerun on alternate row annotations, and reviewer outputs are unchanged.
Recomputing the oracle from each alternate reference would restore structural agreement
with that reference, which would not resolve disagreement about the underlying labels.

## Paired evidence and uncertainty

The contract-test comparison has four programs with false clearance under basic CI
but not under contract tests, and zero with the reverse outcome. Under a hypothetical
fair-direction model for independent discordant pairs, the two-sided probability is
`2 × (1/2)^4 = 0.125`. The post-study Holm diagnostic across three non-oracle contrasts
is 0.375. Coverage and LLM review have no discordance on the primary program endpoint;
that does not establish equivalence or adequate statistical power.

The original percentile bootstrap range for the contract-test reduction is
0.0833–0.5833. It describes resampling of the twelve enrolled programs. Its exclusion
of zero should not be promoted to a confirmatory claim. The exact discordance diagnostic
and the percentile range are different procedures; they need not agree at small sample
sizes. Curated programs, overlapping faults and nonrandomized safeguards also prevent
assuming that either procedure supplies a population inference. The original protocol
already specified descriptive comparisons rather than significance tests; the audit
makes that restriction concrete.

Binomial intervals remain conditional model calculations. They do not estimate failure
of the trusted kernel, annotation error, defect prevalence or severe-harm probability.
No multiple-comparison correction can repair a missing sampling or transport model.

## Fault-family sensitivity

For LLM review and basic validation, four of ten faulty evaluation programs produce at
least one false clearance. There are five declared fault families. Equal family weighting
gives 33.3%, compared with 40% when each faulty program receives equal weight. Omitting
one family at a time gives 25.0%–57.1%. These changes show dependence on cohort composition.
They are neither cross-validation nor evidence of performance on unseen fault families.
The full table, including safeguards with zero observed events, is retained in the audit.

## Forecasts and qualification

The primary fault-cohort forecast predicted 1.25 false-clearance events; four occurred.
Its Brier score is 0.3156, compared with 0.2500 for the constant-0.5 baseline and 0.3300
for the pooled-development baseline. Reporting only the pooled comparator would overstate
the benefit of the forecast. Predictive interval inclusion in one batch does not validate
calibration. The findings now show both baseline scores for all four reviewer forecasts.

The initial numerical judge failed qualification (29/48). The guard subsequently
produced policy-consistent answers on fresh cases, but it did not make the underlying
LLM a qualified judge. Code-review behavior is a separate task; it has no independent
human-expert calibration or multi-reviewer replication in this release. A successful
model call can still yield an unusable review under the strict schema/reason contract.
All such outcomes remain in the denominators.

## Evidence still required for broader claims

A stronger frontier-risk study would require independently authored workflows and
faults, multiple capable reviewer models, prespecified sampling and loss criteria,
label adjudication appropriate to the intended harm construct, and tests of adaptive
agent behavior. The current study measures annotation-analysis integrity; it does not
measure autonomous research sabotage or catastrophic harm. The assurance disposition
therefore remains reassess for an operational risk decision. These evidence gaps cannot
be resolved by changing labels, adding software tests or strengthening resume language.

## Reproduction and primary references

Run `python scripts/audit_research_design.py --verify`. The
[machine-readable audit](../../results/v09-research-audit/summary.json) retains all
alternate-reference metrics, paired diagnostics, fault-family results, frozen forecast
scores and input/implementation hashes. `scripts/reproduce.py` and CI run both audits.
The original benchmark outputs remain distinct from this post-study analysis.

Risk and coverage are reported together, consistent with the selective-prediction
framing of [Geifman and El-Yaniv, SelectiveNet, ICML 2019](https://proceedings.mlr.press/v97/geifman19a.html).
The conditional binomial diagnostic follows the
[SciPy binomial-test specification](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html).
The bootstrap interpretation distinguishes paired resampling from the random-sampling
conditions in the [SciPy bootstrap documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html).
These references inform the audit; they do not establish that this cohort satisfies
population assumptions or that the project implements SelectiveNet.
