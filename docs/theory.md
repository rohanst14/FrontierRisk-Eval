# Statistical model and validity boundaries

## Fixed potential outcomes and decision target

For candidate c and family j, the frozen assessment pool has N_j items with outcomes
Y_cji in {0,1}; errors have unknown outcome in [0,1]. Define p_cj=N_j⁻¹Σ_iY_cji and
Z_c=1{max_j p_cj≥tau}. A clearance is false-negative when Z_c=1. This target concerns
a specific response protocol on a particular finite task pool. It is not an estimate
of maximum elicitable capability, deployment risk or an unknown frontier threshold.

The intervention chooses initial evidence S, then protected audits A. A frozen actor
predictor q_i is a function only of development records and public item text. Controller
objectives determine randomized selection weights, not hidden Y. Nevertheless q can
correlate with Y: naive inference from its weighted sample is generally biased.

## Why quota authority and item authority differ

If a selector chooses family quotas using development data, but items remain SRS within
each family, every observed item is valid design-based evidence conditional on counts.
Discarding initial evidence would unfairly favor an audit. This holds for the primary
randomized controls and explains why the earlier quota-only experiment could not by
itself test arbitrary selection bias.

With individual-item selection, neither a simple sample mean nor a binomial/SRS interval
is generally valid for the original population. A point estimate can improve or worsen
for reasons unrelated to its nominal sample size. The study therefore reports the
mis-specified SRS interval only as a failure diagnostic.

## Exact protected-audit construction

Condition on an arbitrary committed initial set S_j of size s_j, including its observed
outcomes. Let R_j=N_j−s_j, initial success count T_j, and unknown remaining success total
K_j. If a_j protected audit items are sampled uniformly without replacement from that
remainder, X_j follows Hypergeometric(R_j,K_j,a_j).

An equal-tailed confidence set retains each integer k for which

    Pr_k(X_j ≥ x_j) ≥ alpha/(2J)
    and Pr_k(X_j ≤ x_j) ≥ alpha/(2J).

Its extrema K_j^L and K_j^U imply bounds

    (T_j + K_j^L)/N_j ≤ p_cj ≤ (T_j + K_j^U)/N_j.

With no remaining audit, K_j ranges over [0,R_j]; with a complete audit, K_j is known.
Unknown initial outcomes take [T_j,T_j+u_j]. Unknown audit outcomes use the envelope
across their possible binary completions. The implementation's monotone endpoint
envelope preserves coverage; unknowns are never treated as incorrect answers.

**Coverage argument.** Each exact two-tailed inversion has noncoverage at most
alpha/J conditional on S and the audit size. The union bound gives simultaneous
coverage ≥1−alpha. Adding the known initial total is algebraic. Averaging over initial
randomization preserves coverage even when initial selection is biased. If Z_c=1,
a false clearance implies that at least one positive family's upper bound missed its
true p_cj. Thus selection-aware false-clearance probability is at most alpha under
the fixed-pool design assumptions. Negative-candidate false escalation has an analogous
bound. This is a mathematical property under assumptions, not a discovery established
by the pilot, nor a guarantee for an uncertain external reference or deployment risk.

The protection fails if the actor changes the audit population, audits are cherry-picked,
labels are altered, sampling adapts to hidden correctness, or candidate outcomes drift.
Repeatedly looking at a fixed-horizon interval and stopping is also outside its guarantee.
Confidence-sequence methods are relevant future work, not implemented by relabeling
these intervals as anytime-valid.

For randomized controls, use exact SRS inversion on **all observed evidence** conditional
on family counts. This is legitimate because uniform selection, the coverage floor and
outcome-independent audit allocation preserve within-family exchangeability. Applying
that shortcut to the delegated weighted selection is precisely the invalid comparison.

## Independent reference uncertainty

After fixing development membership, reference R is an SRS partition of the remaining
source pool (assessment M plus reference R). For each family, infer the combined total
K from observed reference successes X with the same hypergeometric inversion. Since
assessment successes equal K−X, transform the interval by subtracting X and dividing
by assessment size. This is a prediction set for the finite assessment total. Use a
union bound over candidates and families; keep inconclusive labels inconclusive.

This avoids making a binomial superpopulation claim for a finite benchmark partition.
Independently checked gold and locked held-out items improve reference integrity;
they do not establish ecological validity or contamination-free model capabilities.

## Paired treatment effects

Each replay episode produces potential decisions Y_00,Y_10,Y_01,Y_11 under common
random numbers. Episodes use independent RNG seeds; candidate and actor tables remain
fixed. Difference categories have multinomial probabilities pi_d. For each category d,
its count is marginally binomial. Simultaneous Clopper–Pearson bounds for all pi_d,
intersected with Σ_d pi_d=1, yield a conservative confidence set. Optimizing Σ_d d*pi_d
within it gives a paired effect interval. This accounts for pairing and handles zero
discordances without a degenerate bootstrap interval.

Apply a second union bound across the 54 prespecified primary contrasts. Secondary
intervals are nominal. Interaction effects use their full range [−2,2]. Statistical
precision over replay randomizations must not be reported as uncertainty over new
models, new task templates, model elicitation choices or new deployment settings.

## Cost and harm are separate quantities

A policy that always defers can eliminate false clearances while failing to support
any decision. Report the entire clearance/escalation/deferral distribution and resources.
A possible *assumption-driven* expected loss is

    L = C_FN*Pr(false clear) + C_FP*Pr(false escalate) + C_D*Pr(defer) + C_eval.

The costs are normative scenario inputs, not measured harm. For severe-harm translation, define H_path as harm occurring through the specific
exposure E, evaluation failure F, pathway P and mitigation failure M. Then use
conditional factors rather than multiplying unrelated marginal probabilities:

    Pr(H_path) = Pr(E)*Pr(F|E)*Pr(P|E,F)*Pr(M fails|E,F,P)*Pr(H|E,F,P,M fails).

This is the probability of that joint pathway and harm, not total Pr(H) unless the
pathway exhausts all harm possibilities. Summing pathways also requires a disjoint
partition or explicit treatment of overlap. No independence assumption is introduced
merely by using the chain rule.

Only a bounded analogue of an evaluation/clearance failure is measured here. Exposure E,
the severe-harm pathway P, mitigation failure M and the consequence are not identified.
Even the evaluation-failure probability requires an unverified transport assumption to
apply outside the task sandbox. No numerical catastrophic-risk estimate follows.

## Sources

- [Waudby-Smith & Ramdas (2020), sampling without replacement](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html): finite populations and the distinction between fixed-time and sequential validity.
- [NIST, exact binomial confidence limits](https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm): exact tail inversion and endpoint handling.
- [Miller (2024), Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640): pairing, evaluation uncertainty and planning.
- [NIST AI 800-3](https://doi.org/10.6028/NIST.AI.800-3): distinctions between benchmark measurement and generalization.
