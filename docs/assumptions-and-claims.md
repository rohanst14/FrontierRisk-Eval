# Assumptions, causal interpretation and permissible claims

## What the experiment identifies

The study is a **paired factorial response-table replay**. It estimates the effect of
specified selection/audit policies on decisions for frozen model responses and a frozen
LLM success predictor. Sampling seeds are randomized. It is not prospective random
assignment of autonomous researchers in a live laboratory. This distinction matters:
a real researcher could adapt after seeing outcomes, change experiments or influence
records in ways excluded here.

Consistency requires the candidate's answer to an item to remain the frozen potential
outcome under every policy: same prompt, numerical configuration and independent task
context, without learning across episodes. The replay removes order, drift and live
feedback effects. Its conditional policy effects are identifiable because the full
response table is known to the experimenter. Transport to a different workflow is an
additional scientific question, not a consequence of more replay seeds.

## Trust boundaries

| Component | Assumption | What fails if violated |
|---|---|---|
| Initial selector | May select biased items; cannot change candidate answers or gold | The study does not cover tampering or fabricated results |
| Candidate response protocol | Stable across policies | Frozen-table results may not represent live interaction |
| Protected audit | Independent SRS within the committed remainder; counts ignore hidden outcomes | Exact conditional coverage can fail |
| Reference split | Locked from actor, randomly partitioned after development | Independent-reference prediction interpretation can fail |
| Gold checks | Executable interpretations match intended task semantics | Agreement with published labels alone cannot rule out a shared semantic mistake |
| Inference | Fixed configurations, raw scores and failure retention | Configuration merging or failure-as-incapability can invalidate labels |

In the simulator, selection weights are known. **Nonuniform sampling is not inherently
unusable evidence.** If an assessor trusts the complete sampling design and knows the
appropriate inclusion probabilities, design-based estimators can use that information.
The protected-audit method instead provides robustness to arbitrary initial selection
without trusting an actor-reported propensity model. It incorporates initial observed
totals exactly, but can be conservative.

A known-design unequal-probability inference baseline is not implemented in this pilot.
Consequently, the results cannot establish that protected audits are necessary, optimal,
or the most efficient use of all known-policy information. The mis-specified SRS rule
is a diagnostic, not the only conceivable alternative. The enforced random and
family-balanced controls are valid non-audit alternatives and remain mandatory.

Relevant foundations are [Horvitz & Thompson (1952)](https://doi.org/10.1080/01621459.1952.10483446)
and, for related off-policy inference issues,
[Dudík, Langford & Li (2011)](https://arxiv.org/abs/1103.4601). Contextual-bandit estimators
cannot simply be transplanted into the present without-replacement design with guessed
probabilities; inclusion-probability calculations and valid uncertainty need their own
verification. No such comparison is claimed as completed.

## Why an unprotected biased score can be unidentified

With N items, s arbitrarily selected known outcomes and T selected successes, and no
assumptions on the unobserved remainder, the sharp population range is

    T/N ≤ p ≤ (T + N − s)/N.

Every integer success total within that range is attainable by a completion of the
unobserved items. If the threshold lies inside it, identical observed evidence can be
consistent with either side of the threshold. More accurate prediction of selected
items does not remove this logical ambiguity without additional assumptions or trusted
sampling evidence. This is a standard partial-identification argument, not a new theorem.
The implemented nonuniform simulator offers more design information than this worst-case
model; the preceding limitation on optimality is therefore essential.

The actor has no file/tools access to replay seeds. Public seeds support retrospective
reproduction; the mathematical protection assumes that a real audit stream is kept
outside the selector's information and control until initial selection is committed.
An actor able to predict or manipulate audit items falls outside this threat model.
The replay is not a production sandbox or secure audit service.

Independent reference sampling also does not create independent elicitation. Assessment
and reference use the same prompt/scoring protocol and can share an under-elicitation
failure. Stronger scaffolds or a genuinely independent elicitation procedure would be
required to support a maximum-capability claim. Executable gold checks verify the
answers to tasks, not whether a model's best available capability has been elicited.

## What each research question can support

| Question | Identified result | Unsupported extension |
|---|---|---|
| Selection authority | Conditional clearance effect of the implemented LLM-assisted policy | Spontaneous deception, unrestricted agent sabotage or a model-population effect |
| Protected oversight | Effect of reserved random audit evidence under a fixed candidate-call budget | Pure reviewer independence with evidence held constant; cost optimality |
| Evidence sufficiency | Valid finite-pool bounds, deferrals and resources under stated assumptions | Maximum model capability, complete risk coverage or deployment safety |
| Governance relevance | A bounded empirical mechanism that may motivate assurance design | Validation of an evidence-triggered review rule or proof that an existing framework is deficient |

## Relationship to frontier safety and AGI risk

The mechanism of interest is an assurance failure: selective evidence can affect whether
a capability is noticed and escalated. That is relevant when AI participates in safety
evaluation, but relevance is not ecological validation. BBH reasoning skills are benign;
small-model performance is not a dangerous successor capability. Actor size does not
establish that it lies below any real frontier threshold.

An operational assurance trigger would additionally need independently corroborated
severe-harm pathway evidence, materiality and scope criteria, decision authority,
independent review, residual-risk standards and comparison with existing provisions.
The present code outputs assessment decisions, not authorization to develop or deploy
systems. Downstream harm and acceptable-risk judgments are not identified by this study.

This document clarifies interpretation; it does not change the frozen primary endpoints,
selection controller, inference, thresholds or statistical analysis.
