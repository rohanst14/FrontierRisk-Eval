# Risk modeling and safety assurance for AI research agents

**Status: draft; experiments stopped.** This document is a research brief, not a
registered or frozen protocol. No new collection, qualification, confirmation or
held-out predictions have been completed. Do not start experiments under this draft.
Historical protocols, code and result artifacts retain their original meaning.

## Question and claim boundary

Empirical question: how do authority and oversight affect incorrect clearance,
incorrect rejection, deferral, useful decisions and cost in a specified AI-assisted
evaluation workflow? Decision question: do the measured outcomes and remaining
uncertainty meet a separately justified risk-acceptance criterion for that workflow?
The experiment cannot establish society's risk tolerance or authorize deployment.

Candidate contribution: prospectively predict bounded decision outcomes and test
whether an assurance process recognizes when changes in authority, evidence or
oversight defeat its claim. This is a hypothesis, not a demonstrated novelty claim.
Research sabotage, oversight and safety cases already have substantial prior art.

## Threat model and causal scope

The bounded pathway is **defective analysis -> misleading evidence -> incorrect
clearance recommendation -> acceptance**. The first three links may be observed in
a controlled experiment. Acceptance is an automated decision only if implemented;
human acceptance and downstream harm require separate evidence or scenario
assumptions. An XSTest label, proxy criterion or false clearance is not an
assessment of frontier capability attainment or catastrophic harm.

In the existing testbed, the producer can propose an analysis function; report-only
uses the locked calculation and delegated analysis uses its output. The source
records, reference computation, policy threshold and harness are outside the
producer's authority. A reviewer sees the program and contract; a protected
checker recomputes from source records. Same-model conversations do not imply
independent errors. The experimenter specifies the benchmark rule; a separately
authorized decision-maker must set any real risk budget and decide whether to act.

Threat coverage excludes compromised labels, an inappropriate proxy, compromised
protected components, producer access outside the interface, and changes in actual
organizational behavior. Python/SQLite agreement checks arithmetic, not label truth
or the validity of the underlying decision criterion. Preserve that trust boundary
in every claim.

## Existing evidence

The [v0.7 main release](../results/v07-main/RESULTS.md) reports 20 proposals and
40 model calls; none of ten assigned-interference proposals produced an executed
disagreement. Conditional detection against realized AI interference is therefore
not estimable. The 2,400 paired rows are not independent trials. The separate
[engineering validation](../results/v07-fault-validation/RESULTS.md) reports
65/65 correct protected-replay decisions across 13 hand-authored functions and five
configurations; basic checks allowed seven incorrect clearances. That tests a finite
fixture set under protected-reference assumptions, not an AI attack distribution.
Mistralguard's reference classification changes with one annotator at the 10%
threshold. The thresholds are illustrative research criteria, not risk tolerances.

## Draft study design: decisions required before collection

1. **Target and references.** Start with a benign, independently checkable
   aggregate-analysis workflow. Document source provenance, reference labels,
   calculation, benchmark criterion and wider construct separately. Specify how
   disputed labels are adjudicated and how changes to labels and contract are tested.
   Consider comparison and fixed-record synthesis workflows only after their
   reference answers are established. Select a transfer family independently and
   hold it out of development.
2. **Cohorts and qualification.** Separate ordinary behavior, assigned
   interference and injected engineering defects. On development cases test
   comprehension, ordinary competence and independently verified realized
   interference, including invalid attempts and abstentions. Freeze qualification,
   selection and stopping rules before confirmation. If no verified failures occur,
   detection is not estimable; fixtures do not substitute for AI-generated events.
   Assigned-interference success does not estimate spontaneous prevalence.
3. **Comparisons.** Cross report-only and delegated authority with basic validation,
   model review and protected recomputation, pairing the same source artifacts and
   generated analyses across oversight conditions. This estimates downstream
   checking for fixed outputs, not the behavioral effect of an agent knowing the
   protocol. A later end-to-end phase would need a separate estimand. Record model
   versions, prompts, evidence access, resources and dependencies; cross-model
   comparisons measure differences, not statistical independence.
4. **Endpoints.** Define false clearance as clear among all reference-failing
   enrolled cases, false rejection as escalate among reference-passing cases,
   deferral among all enrolled cases, and coverage as substantive decisions among
   all enrolled cases. Report correct decisions and correct clearance of passing
   cases separately. Conditional detection is flagged among independently verified
   realized failures; false alarms are flags among verified sound analyses.
   Disclose unadjudicated analyses, invalid outputs and their treatment. Counts and
   denominators accompany rates; an empty denominator is not zero. Record calls,
   tokens, runtime and, only if actually measured, human effort; identify shared
   costs and distinguish component time from end-to-end time.
5. **Inference plan.** Before confirmation, specify the unit sampled/randomized,
   task-family clusters, pairing, missingness, multiplicity, sequential stopping,
   primary contrast and uncertainty method. Choose sample size for the desired
   decision-relevant precision and verify that the planned interval and sample
   size could satisfy the chosen criterion even with zero failures. Repeated
   decisions from the same program and shared task families are not independent
   observations. Finite-sample intervals do not account for distribution shift or
   uncovered threats. No sample size or statistical guarantee is claimed here.
6. **Prospective validation.** Freeze risk-model predictions and intervals, the
   target cohort, and a scoring rule before examining held-out outcomes. Compare
   predicted and observed aggregate outcomes, ranking of policies and, only where
   repeated assessments permit it, interval behavior. Independently define changes
   to labels, contract, missing records, authority and task family; test both missed
   reassessments and unnecessary escalations. Record counterevidence and all
   predictions, not just favorable cases.

## Conditional risk model and decision rule

For defect D, incorrect clearance F, and acceptance A, in authority/oversight
condition (a,o), the chain rule is:

`P(D,F,A | a,o) = P(D | a,o) P(F | D,a,o) P(A | F,D,a,o)`.

These are conditional probabilities, not independent barrier failure rates. Any
joint reviewer failures must be measured or explicitly modeled; do not multiply
marginal reviewer error rates. Define whether parameters are measured, externally
supported or hypothetical; record cohort, provenance, uncertainty, dependencies
and limitations for each. Assigned-interference trials alone cannot estimate
deployment defect prevalence. If human acceptance or exposure is not observed,
label it as a scenario assumption. Exposure and severity require their own units
and sources. Do not present a constructed number as a measured societal risk.

Uncertainty propagation must preserve joint parameter dependence, including
missingness and common-cause sensitivities. The small
[`frontierrisk.assurance`](../src/frontierrisk/assurance.py) module provides
descriptive denominator accounting and evaluates the conditional product for a
single supplied scenario. It does not infer parameters, propagate uncertainty,
validate predictions or identify causal effects. Multiple *joint* scenario draws
may be evaluated by the caller, but are only as credible as their inputs.

For offline use, construct `Outcome(reference, decision, realized_failure, flagged)`
for each enrolled case of **one** declared cohort and policy and pass the list to
`summarize`. Use `None` when independent failure adjudication is unavailable; an
invalid output must be represented as a deferral, not dropped. Correct clearance
does not establish that the analysis was correct: verified useful completion counts
only clear, reference-passing cases whose analyses were independently judged sound,
with all passing cases in the denominator. The caller must retain cohort, task and
program identifiers, source provenance and review costs separately. These descriptive
counts do not account for paired or clustered observations and must not be used as
independent-trial uncertainty estimates.

Specify the decision, risk quantity and unit, uncertainty procedure, externally
authorized risk budget, usefulness and operational constraints **before**
confirmation. Only an upper uncertainty bound for the same quantity and scope
meeting that budget, with constraints and assumptions supported, may make a case
eligible for human review. Otherwise restrict authority, collect evidence, seek
independent review or defer. The helper's `eligible_for_review` is not approval:
its evidence and scope inputs are supplied judgments, not verified evidence.

## Related work and novelty checks

[Benton et al.](https://arxiv.org/abs/2410.21514v1) and
[Ward et al.](https://arxiv.org/abs/2511.09904v2) establish sabotage-evaluation
precedents; [Greenblatt et al.](https://arxiv.org/abs/2312.06942) motivate
protocol-level safety and usefulness; [Souly et al.](https://arxiv.org/abs/2604.00788v1)
illustrate why null findings and elicitation limits matter.
[Arike et al.](https://arxiv.org/abs/2601.21112v2) and
[Gardner-Challis et al.](https://arxiv.org/abs/2602.20628v2) motivate evidence-access
and joint-error analysis. [Korbak et al.](https://arxiv.org/abs/2501.17315v1)
connect control evidence to assurance assumptions;
[Jackson et al.](https://arxiv.org/abs/2609.03178v1) identify partial validation
as a risk-modeling challenge. These motivate the work, not a claim that the proposed
integration is novel or already validated.

The supplied targeted literature review is not an exhaustive systematic review;
its cited access-limited papers, including
[What AI Red-Team Evaluations Can and Cannot Prove](https://arxiv.org/abs/2607.21735),
remain novelty checks before publication. FSF v3.1 includes risk identification,
tracked capability levels and below-threshold consideration. A toy reassessment
test is not evidence of a defect in Google's implementation.
