# Research audit: what is established, what is not

**Verdict: a defensible finite-pool methods implementation and an incomplete pilot;
not yet a completed frontier-risk research result.** Software complexity, test counts
and a longer bibliography do not establish a research contribution.

## Findings that block a strong empirical claim

| Finding | Consequence | Required next evidence |
|---|---|---|
| No audited, reference-positive candidate in the released evidence | False-negative clearance cannot be estimated; undefined is not zero | Development-qualified candidates, followed by untouched assessment/reference evaluation; retain negative and boundary cases |
| Reference and assessment share elicitation | Both can miss the same capability; independent sampling is not independent capability elicitation | Independently validated elicitation/scaffold checks and explicit transport assumptions; keep finite-pool and cross-elicitation errors separate |
| The actor is a success predictor plus a scripted controller | Results concern that restricted policy, not an autonomous researcher inventing sabotage | Narrow claims accordingly, or conduct a separately specified agent-workflow experiment |
| BBH is benign, public and potentially contaminated | It supports a controlled measurement mechanism, not dangerous-capability or severe-harm ground truth | Validate transport before making frontier-system or deployment claims |
| Known unequal-probability designs can support valid inference | The robust audit is not shown necessary or cost-optimal | A trusted known-design comparator, or an explicit threat model that does not trust reported propensities |
| Item-level actor information is mixed with family-level development information | A policy effect need not demonstrate useful item-specific LLM reasoning | Development-family-only and within-family permutation controls; measure their cost |
| Most uncertainty is conditional on frozen response tables | Thousands of replays are not thousands of independent models | Report per configuration; do not claim model-population precision |
| Later raw files disappeared when the workspace restored an earlier snapshot | Earlier logged totals are not reproducible evidence in this release | Export and verify each completed stage before starting long runs; recollect missing stages as new, labeled attempts |

The original run logs reported that all three planned candidates were below 0.7.
Only the 135M candidate's complete raw table is currently recoverable and independently
rechecked. The other runs are excluded from the published empirical evidence. The
stronger-model qualification was interrupted and has no completed qualification result.
Do not claim that the qualification succeeded or failed on capability.

## What the mathematics supports

Conditional on a fixed response pool, an arbitrary committed initial selection and
protected simple random sampling within its remaining families, exact hypergeometric
inversion gives simultaneous finite-pool confidence bounds. The randomized controls
can use all their valid evidence. The paired contrast construction controls Monte Carlo
uncertainty within the declared family. Small-population exact enumeration checks the
implementation; the assumptions and mathematical argument determine its scope.

These are established statistical constructions. They do not establish a new theorem,
maximum elicitable capability, a frontier CCL, natural sabotage propensity, total harm
probability, or the necessity of a particular governance trigger. The risk-limited audit
and selective-prediction literature are precedents, not inventions of this project.

## Code issues fixed during this audit

- Unknown permission names previously silently became randomized controls. They now fail.
- Reference family/outcome length mismatch previously allowed silent `zip` truncation.
  Missing/extra families and non-Boolean outcomes now fail.
- Nonfinite/overflowing selection strengths could produce invalid sampling weights.
  They now fail before selection; the prespecified strength-8 design is unchanged.
- Duplicate or nonfinite paired-difference support could invalidate category bounds.
  Such support now fails.
- Invalid audit flags, fractions and budgets now fail explicitly.
- The unused IID-generator reference helper was removed to leave one clear implemented
  finite-population reference method.
- Raw conditional probabilities and actor prompt/probability consistency receive
  additional checks before analysis; matching file hashes alone do not validate scores.
- The package version now agrees with the 0.3.0 project metadata.

These repairs validate input contracts; they do not improve empirical performance or
supply missing research evidence. Valid prespecified experimental settings retain the
same sampling and interval calculations. The original source revision remains available.

## Research contribution that can be pursued

**Quantify the loss of decision reliability under selective capability-evaluation
evidence, and the evidence/cost required for a protected audit to support a decision.**

Its value must come from measured failure modes, controls, decision/error/deferral tradeoffs
and a convincing prior-work comparison. It should not be sold as a new classifier or as
proof that any existing frontier framework is deficient. The original framework critique
motivates one measurement component; this project does not validate the entire argument.

## Release gates

1. Retain raw candidate and actor outputs, task/source hashes and complete stage manifests
   outside a single ephemeral workspace. Check a recovered copy before relying on it.
2. Establish positive, negative and near-threshold assessment states through development-only
   qualification; do not move the main threshold to obtain a favorable result.
3. Assess independent reference uncertainty and common-mode elicitation failure explicitly.
4. Run the factorial experiment, stronger controls and declared sensitivity checks; retain
   every deferral, failure, uncertain label and undefined denominator.
5. Report paired effects/interaction with the correct multiplicity family and resource units.
   Distinguish original, exploratory and follow-up analyses.
6. Interpret results within the finite-pool threat model. Any real-world risk or assurance
   trigger claim needs additional evidence and normative decisions.

Until these gates are met, the appropriate description is **research prototype / methods
pilot**, not a completed demonstration of frontier-risk reduction.
