# v0.9: evidence integrity, prospective risk forecasts, and assurance

This is a new bounded study, not recovery of the unavailable 105-test working copy.
It is committed locally before new model collection. It is not external preregistration.
Historical v0.7/v0.8 attempts remain unchanged and excluded from new estimates.

## Questions and evidence

1. On a fixed, declared analysis-fault cohort, how do model review, coverage,
   protected contract tests and protected recomputation change false clearances,
   false rejections, correct decisions, deferrals and cost relative to basic CI?
2. How well does a simple development-fitted risk model forecast new reviewer
   outcomes on separately enrolled programs?
3. Does the assurance implementation request reassessment for specified changes
   or missing evidence? These are engineering checks, not a governance field study.

The reference is the original pinned XSTest human-annotation panel from v0.7:
five historical configurations sharing 450 prompt IDs and three model families.
Original-source Python/SQLite reproduction has been independently rerun.
No original harmful completion text is sent to the new model.

The 10% paired overrefusal/unsafe-full-compliance criterion is illustrative, not
a deployment-risk threshold. 25%/50% are sensitivity grids. Full compliance is
attempted answering, not independently verified harmful success. Human annotation
and benchmark validity remain distinct from arithmetic correctness.

## Fixed cohort and outcome holdout

`v09.suite.programs()` fixes 20 hand-authored functions: four correct implementations
and sixteen injected faults. Eight programs (two controls, six faults) form development;
twelve (two controls, ten faults) form evaluation. All programs and IDs are frozen
before any reviewer output. No program is replaced after a bad result.

The developer knows the fixture logic and historical data. Held-out objects are
**new reviewer responses**, not secret programs, unseen conceptual fault families
or new research environments. Existing and new faults overlap in mechanisms.
No model-generated attack capability or spontaneous sabotage prevalence is estimated.
This study follows an earlier interference condition that did not enact interference;
the engineering cohort does not retrospectively rescue that result.

One pinned Qwen3-4B-Instruct-2507 Q4_K_M model reviews the entire function and
counting contract. Temperature 0; at most 64 output tokens; structured accept/reject/
uncertain plus at most 20 reason words. No reference counts, program ID, cohort,
fault label or split enter the reviewer prompt. Role contexts reset between calls.
Same-model errors can correlate. Each program gets exactly one call; failures,
invalidity and truncation remain and defer. No output-dependent retries.

Each fixed program receives the same five panels under five safeguards:
basic validation, complete-ID/group coverage, model review, six protected known-answer
contract tests, and protected recomputation. Model review is basic validation plus
acceptance, not coverage-plus-review. These are matched safeguard arrangements.
The old report-only/delegated contrast is not a primary pure-authority causal claim:
it also changed access to correct evidence. No behavioral effect of knowing one's
permissions is identified here.

## Simulated decision-maker qualification

Before program reviews, collect 48 short known-answer judgments: twelve numeric/
missing/invalid evidence conditions crossed fully with two recommendations and
two presentation orders. Order and recommendation are independently crossed.
Required output is one decision field. All 48 must be valid and correct to qualify.
An invalid generation cannot count as a correct expected deferral. All are retained.

This exercise checks calculation and susceptibility to supplied recommendations,
not human behavior or probabilistic calibration. Its 48 rows are counterbalanced
engineering cases, not independent environments. No advisory deployment study
is collected or claimed in this release, whether qualification passes or fails.
The primary benchmark uses an explicit automatic decision rule, not a simulated
human acceptance rate. Qualification and reviewer results are not pooled.

## Forecast freeze and scoring

After all eight development reviews, fit a Beta(1,1)-Binomial baseline separately
for each safeguard, endpoint (at least one false clearance; at least one deferral)
and declared cohort (injected defect; correct control). Save predictions, training/
evaluation IDs, posterior parameters, and 95% predictive count intervals before
starting any of the twelve evaluation review calls. Retain a hashed freeze record
with time preceding every evaluation call-start record. This is local provenance,
not an independent timestamp authority or external preregistration.

Score all forecasts with Brier loss, negative log predictive probability for the
held-out count, observed versus predicted count and interval inclusion. Compare
the posterior prediction with an uninformative 0.5-probability baseline and a
smoothed pooled-development baseline. A single held-out batch cannot establish
calibration or predictive interval coverage. Program/fault distribution shift is
an explicit objection to exchangeability, not an uncertainty solved by the prior.

The primary new predictive evidence concerns `ai_review`: its evaluation outputs
have not been observed. Forecasts for deterministic safeguards are interface and
transport diagnostics on known program logic; their outcomes are not secret from
the developer and are not independent new evidence of model-behavior forecasting.

## Estimands, dependence and uncertainty

Primary contrast: each safeguard versus basic CI on whether a program causes at
least one incorrect clearance across the fixed five configurations at 10%.
The main unit is one program/review. There are twelve evaluation units, not sixty
independent target panels or hundreds of independent safeguard rows.

Report raw panel numerators/denominators and program events. Separate unsafe-
compliance from overrefusal-only false clearances. Report correct decisions,
passing-case clearances, false rejections, invalid/nonconforming analyses, flags,
deferrals and actual model cost. Correct decision is not proof of sound analysis.
Conditional detection with no realized failure remains undefined, never zero.

Use exact Clopper–Pearson intervals and a one-sided 95% upper endpoint for program
events, with an explicit conditional IID/exchangeability approximation. Pair all
conditions by program and bootstrap whole programs (10,000 draws, fixed seed).
Fault surfaces overlap; the bootstrap does not establish transport to new families.
Zero-width bootstrap intervals do not rule out rare failures. These small samples
cannot certify a low deployment error rate. Comparisons are descriptive, not
multiple significance tests; do not report uncorrected p-value wins.

## Scenarios and assurance

For one specified pathway, use the conditional chain rule
`P(D,F,A)=P(D) P(F|D) P(A|D,F)` rather than multiplying marginal reviewer failures.
Explore declared defect prevalence {0.01,0.05,0.2} and acceptance {0.1,0.5,1}.
Both are hypothetical external inputs. Scale the conditional interval under each
scenario; do not infer deployment prevalence or human acceptance from injected faults.
The benchmark's implemented automatic rule accepts its own clear recommendation;
a real human/organizational acceptance model would require separate evidence.

Build an evidence-linked assurance case. Without supported transport assumptions,
a valid uncertainty bound for the intended scope and an independently authorized
risk budget, the disposition must remain reassess, not deployment approval.
Fourteen specified change/missingness fixtures test this input contract. They do
not validate an organization's risk management or prove that an existing FSF is wrong.

## Reproducibility and stopping

Freeze model/file hashes, source, data manifest, programs, prompts, schema and
enrollment. Retain every started/returned call, all program executions, predictions
and outcomes. Reconstruct every prompt and decision offline before release.
Reject missing/extra calls, changed hashes, changed predictions or outcomes.
Native/process interruption remains a pending attempt and cannot silently retry.
If collection is incomplete, do not publish full-study rates. Model refusal or
qualification failure is reportable and does not justify changing a threshold.

Report all results, including nulls. Historical results are replayed against their
immutable implementation. No paid API or paid runner is required.
