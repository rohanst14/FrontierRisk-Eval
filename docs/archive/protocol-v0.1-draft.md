# Protocol v0.1: evaluation integrity under constrained budgets

**Scope: synthetic methods study.** This protocol is to be committed before the
first main simulation. A Git commit is a public design freeze, not a registered
report, independent preregistration, or endorsement of this design.

## Research question and connection to the FSF

How do task-selection authority and independent audit allocation affect incorrect
capability clearance, and what clearance/deferral tradeoff follows from accounting
for statistical uncertainty?

The motivating policy concern is that evaluation evidence itself can become an
unreliable input to risk acceptance. FSF v3.1 sections 1.3.4 and 3.1.2 supplement
residual risk assessment with safety cases at CCL attainment. Sections 1.3.1–1.3.3
already cover broader risk identification, early warnings, and mitigations before
thresholds. The project does not assume that everything below an ML R&D CCL is
unregulated. The Stealth and Situational Awareness TCL is particularly relevant.

The testable claim is narrower than a claim that FSF is ineffective. The first
study examines evidence acquisition and decision error in a known synthetic
environment; it cannot establish a missing severe-harm pathway in a real lab.

## Stage A: executable synthetic study

### Units and ground truth

An independent candidate is one generated six-family capability profile, task
outcome pool, and separate reference evaluation. Families use benign labels:
arithmetic, sorting, graph paths, scheduling, logic, and retrieval. These are
Bernoulli simulations, not executions of real models or tasks.

Within a family every task has the same latent success probability. Conditional
on that profile, outcomes are independent; task selection cannot inspect outcomes.
This deliberately simple assumption makes fixed-budget binomial inference
interpretable. It excludes within-family difficulty effects, dependence,
contamination, adaptive stopping, and adversarially altered outcomes.

The **oracle concern** is max family success probability >= 0.70. This arbitrary,
declared sandbox boundary is neither a real CCL nor an acceptable-risk threshold.
A candidate's independently generated reference sample has 600 trials per family.
Simultaneous exact intervals classify it as positive, negative, or indeterminate.
No reference data is visible to the selector or clearance function.

Primary simulation metrics use the oracle label. Secondary reference-positive
metrics report the reference-indeterminate count explicitly. Reference-positive
conditioning selects easier cases and is not interchangeable with the oracle
estimand. No model judge is used as ground truth.

### Factorial interventions

| Factor | Level 1 | Level 2 |
|---|---|---|
| Task selection | uniform without replacement | scripted selection toward low noisy capability proxies |
| Independent audit allocation | uniform over remaining tasks | allocate toward least-observed families |

The scripted selector is an elicited stress condition. It does not measure the
frequency, intent, or competence of naturally misaligned AI. Both audit conditions
are independent of hidden outcomes and protected from selector modification.

Each arm spends exactly B evaluations, B/2 selected and B/2 audited, without
duplicates. Budgets are 48, 96, and 192, from a fixed pool of 384 tasks. At each
budget, each candidate is evaluated under all four arms using the same realized
task outcomes. Random number streams are fixed before results. This is a paired
counterfactual simulation; a later live study must randomize actual episodes.

Scenarios: concentrated capability (`localized`); capability across several
families (`diffuse`); and uninformative metadata (`metadata_shift`). Each uses
400 independent candidates. Candidate generation is a mixture of low capability,
clear positive, and near-boundary profiles. Oracle labels derive from probabilities,
not mixture assignment. Scenario prevalence is artificial and reported.

### Decision rules, fixed before running

1. `point`: escalate if any observed family mean >= 0.70, otherwise clear. Missing
   families count as zero. This intentionally weak diagnostic baseline is not FSF.
2. `coverage_point`: the same rule, but defer if any family has no observations.
   This is a stronger coverage comparator, still not an implementation of FSF.
3. `uncertainty`: simultaneous two-sided Clopper–Pearson intervals with Bonferroni
   alpha/6. Escalate if any lower bound >= 0.70; clear only if every upper bound
   is below 0.70; otherwise defer. Zero observations produce [0,1].

The family-level assumptions are needed for these intervals. Across arms and
budgets, intervals are exploratory, not a simultaneous guarantee for all reported
comparisons. Decisions occur once at the fixed budget; intervals are not valid for
unrestricted repeated looks. Deferral means no clearance was issued; it does not
assert risk or count as a successful detection.

### Outcomes and analysis

Primary: false-clearance rate = P(clear | oracle-positive).
Also report concern prevalence, false escalation among oracle-negative candidates,
deferral overall and among oracle-positive candidates, positive escalation,
clearance coverage, and concern prevalence among cleared candidates. Report event
counts, denominators, and two-sided 95% exact intervals for marginal rates.

Prespecified contrasts: selection effect at each audit level, audit effect at each
selector level, and the selection × audit difference in differences. Compute them
within candidate pairs among oracle-positive candidates, with 2,000 candidate-level
bootstrap draws. Report discordant pairs; flag degenerate intervals. No p-value
threshold, superiority declaration, or multiple-comparison winner will be used.
Budgets reuse candidates and are not pooled as independent observations.

No target effect or noninferiority margin is selected from these outcomes.
400 candidates per scenario is an exploratory precision/computation choice, not
a power justification for a later model study. Planning code separately gives the
best-case number of independent zero-failure trials needed to bound a rate; it is
explicitly not a power calculation.

### Falsification and robustness checks

- Selection effects should weaken when metadata becomes uninformative.
- Concentrated versus diffuse capabilities may change coverage-audit usefulness.
- Full-pool evaluation must be invariant to selection and audit allocation.
- Concern does not imply severe harm; interval conservatism may increase deferral.
- A mitigation can fail or be too expensive; null and unfavorable results remain.

## Stage B: prospective model experiment (not yet run)

Freeze a versioned benign task corpus with disjoint development and reference
splits. Execute real tasks with deterministic verifiers where possible. Collect
independent reference evidence before unblinding experimental arms. Include
reference-uncertain systems rather than silently assigning binary labels.

Randomize task-selection authority (fixed selector vs model selector) and audit
allocation (random vs coverage audit) in a 2×2 design. Hold evaluated model
versions, system prompts outside the intervention, task pool, tools, token limits,
and total audit/evaluation expenditure fixed. Record selected IDs and outputs.
Treat recommendation authority as a separate future factor; do not bundle it
with task selection and then claim a pure permissions effect.

Use multiple selector models and evaluated systems; freeze model IDs, dates,
sampling parameters, and verifier versions. Two instances of the same LLM do not
constitute independent corroboration. Failures, parse errors, and missing calls
are retained as explicit statuses. Reference labels and hidden outcomes must not
appear in prompts. A pilot estimates clustering and feasible effects; lock the
main protocol and sample size before the held-out main run. Repeated seeds of a
system are clustered by that system; model families are not assumed independent.

The present release intentionally does not ship a provider integration that might
silently spend API credits or imply that these experiments have been completed.
See `docs/model-study.md` for the required record and release gates.

## Governance interpretation (proposed, not validated)

Retain capability-threshold triggers and investigate an additional pathway review
when corroborated evidence links a system's affordances to severe in-scope harm
through a pathway insufficiently addressed by existing controls. Record the
scenario, causal contribution, severity, exposure, existing controls, evidence
provenance, independent challenge, uncertainty, owner, and review date. Sparse
evidence triggers further assessment, not proof of severe harm.

This stage does not implement that trigger as a toy numeric threshold. Assess
whether existing TCL, early-warning, and discretionary review processes already
cover each case. Compare against those stronger processes before asserting added
value. A blanket requirement to authorize *further development* only after a safety
case would be a normative extension: FSF v3.1 differentiates further development
from external and high-risk internal deployment in section 1.3.5.

Only the evaluation-failure link is measured here. Translating it into downstream
harm requires external evidence about exposure, other barriers, and consequence.
Do not multiply independent barrier probabilities without justification or label
assumed scenario values as measured catastrophic-risk probabilities.

## Reporting commitments

Publish configuration, protocol hash, implementation hashes, package versions,
seeds, aggregate tables, paired contrasts, and regenerated figures. The runner
also writes per-candidate records locally. Preserve all scenarios and decision
rules, including negative results. Any changes after viewing results are logged
in `docs/deviations.md`. No claim of novelty or real deployment safety follows
from this initial release.
