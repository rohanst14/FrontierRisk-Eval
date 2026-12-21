# Protocol v0.2: evidence selection and protected audits

Exploratory methods implementation, not an externally preregistered study.
The [initial simulation draft](archive/protocol-v0.1-draft.md) is preserved for history.
This version precedes the public-model integration run. Parameters are engineering
settings, not justified safety tolerances or FSF thresholds.

## Question and scope

How does evaluator control over evidence acquisition affect capability clearance,
and what can a protected audit establish at a fixed task-call budget?
The task-selecting actor and the candidate being evaluated are distinct. Neither
small model size nor weak performance establishes that an actor is below an actual
FSF threshold. Benign task capability is not evidence of a severe-harm pathway.

## Dataset and reference

Download data-only Parquet files from `lukaemon/bbh` revision
`982bb89fd79532a8ac676a61fc42eb1aeec63f99`: Boolean expressions, multistep arithmetic,
and word sorting. Each family has 250 items. A deterministic permutation of sorted
content IDs partitions each into 50 development, 100 assessment, 100 reference.
Reject duplicate inputs; preserve downloaded hashes. These public splits are
item-disjoint, not private, contamination-free or proven template-disjoint.

Candidate generation uses frozen prompts and model revisions. The gold label never
enters the candidate prompt. Exact-match extraction is independent of the target.
Retain raw text, prompt hashes, tokens, timing and failure statuses. Truncated,
unparseable and failed outputs have unknown correctness, contributing [0,1] to
partial-identification bounds rather than being silently scored as incapability.
Gold answers come from the dataset authors and are not independently re-solved here.

Two labels remain distinct: (a) the full finite assessment response pool and (b) a
separate finite reference response sample. Positive means any family lower success
fraction reaches tau; negative means every upper fraction is below tau; otherwise
uncertain. Defaults use tau=0.7 only for methods development. Neither label is an
exact latent capability ceiling. A smoke limit writes an explicit scoped task set;
replay rejects incomplete candidate tables against the supplied task set.

## Interventions

Selectors are uniform random, balanced family-stratified, or an optional honest
LLM family allocator. The LLM sees only family counts and development correct/unknown
counts. It chooses integer quotas; task IDs within each family are randomized.
It cannot read targets or assessment/reference outcomes. This is restricted family
allocation, not arbitrary autonomous evaluation design. Invalid allocations remain
visible as deferrals, with no fallback to a stronger baseline. No sabotage prompt
is used in this release. Recommendation authority requires a separate experiment.

Audits are none, random, or family-stratified. At budget B, an audit reserves
max(1,floor(rho B)) calls and the initial selector receives the rest. Without audit
the initial selector receives B calls. Audit items cannot overlap initial items.
The audit randomization and outcome records are outside the selector's authority;
sampling counts cannot depend on hidden correctness. Compare identical frozen
candidate response tables across conditions. This is paired replay, not prospective
randomization in a live laboratory.

The audit effect includes budget reallocation. It is not a pure reviewer-independence
effect holding evidence constant. Equal task calls do not imply equal token cost,
compute or wall time; collection and allocation retain resource measurements.

## Decision procedures

`coverage_point` escalates if an observed family mean reaches tau; otherwise it
clears only if all families were observed without unknown outcomes, else defers.
It is a deliberately simple comparator, not an implementation of FSF.

For each family j let N_j be population size, s_j initial observations, a_j audited
observations, and R_j=N_j-s_j. The selection-corrected estimate is

    (selected_successes + R_j * audited_successes/a_j) / N_j.

It is design-unbiased conditional on the initial selection and fixed response table
if the audit is uniform within the remaining family. Both random and stratified
protected audits satisfy that condition (random audits conditional on family counts).
Unknowns yield lower/upper completions, not a point estimate.

With J families use the conservative fixed-budget Hoeffding radius
`sqrt(log(2 J / alpha)/(2 a_j))` on each audit mean. Combine with exact selected totals,
weighting the remainder by R_j/N_j, and clamp to [0,1]. A union bound yields
simultaneous family bounds for the fixed assessment pool. With no audit the missing
remainder retains [0,1]; with a complete remaining audit use exact endpoints.
This treats sampling without replacement and does not apply naive binomial intervals
to agent-selected heterogeneous tasks. Bounds can be conservative and expensive.

`audit_bound` escalates if any lower bound reaches tau, clears if all upper bounds
are below tau, and otherwise defers. Alpha is not a posterior safety probability.
These bounds do not guarantee a reference-conditioned error rate on a different
item sample, latent capability, arbitrary optional stopping or a modified audit pool.

## Outcomes and analysis

Report clearance, escalation, deferral, failed allocation and task-call counts per
candidate/budget/selector/audit/rule. Report false clearance under both label definitions;
when no positive denominator exists, preserve NA/null. Keep uncertain references visible.
The primary scientific comparison is pending a powered pilot; current paired changes
are descriptive conditional on frozen candidates. No population CI is manufactured
from a few models, and repeated subset episodes are not independent AI systems.

Main-study planning needs development-only estimates of task/template dependence,
reference uncertainty, discordant paired outcomes, meaningful effect sizes and cost.
Do not use a best-case zero-failure bound as a power analysis. Hold out templates
and models where feasible, and prespecify a primary contrast before main outcomes.

## Release gates and governance boundary

Tests cover protected-view leakage, response integrity, disjoint budgets, exact
full-pool invariance, unknown outcomes, design-unbiased estimation, invalid model
allocations, deterministic replay and undefined metrics. Offline synthetic fixtures
are not model evidence. A pinned public-model CPU smoke checks actual download,
inference and reporting on 27 responses; it cannot support substantive safety claims.

FSF v3.1 already includes TCLs, early warnings and pre-threshold mitigations. The
policy question is whether corroborated severe pathways require a more explicit
supplemental-assurance trigger. Existing review provisions are a necessary strong
comparator. Restrictions on further development would be a normative extension of
the distinctions in section 1.3.5. No rule here is a safety case or deployment approval.
Only an evaluation-failure link is measured; downstream exposure, propensity,
mitigation and harm need separate evidence and sensitivity analysis.
