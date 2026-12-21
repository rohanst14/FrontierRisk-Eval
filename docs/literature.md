# Critical literature map and contribution boundary

This is a targeted methodological review, not an exhaustive systematic review. Sources
are selected for direct relevance to evaluation interference, protocol-level defenses,
reference validity and decision uncertainty. A cited threat model does not establish
natural prevalence; a benchmark result does not validate a governance trigger.

## Closest prior work

| Primary source | What is already established | Consequence for this study |
|---|---|---|
| [Benton et al. (2024), Sabotage Evaluations for Frontier Models](https://arxiv.org/abs/2410.21514) | Evaluation, oversight and organizational decision interference are explicit evaluation targets. | Do not claim to discover evaluation sabotage. Measure a specific decision protocol and its uncertainty. |
| [Gasteiger et al. (2025), Automated Researchers Can Subtly Sandbag](https://red.anthropic.com/2025/automated-researchers-sandbag/) | Assigned malicious objectives can elicit research steering and experiment underperformance; monitoring has limitations. | Separate an elicited concealment stress test from unprompted propensity. Do not infer prevalence from capability. |
| [Ward et al. (2025), CTRL-ALT-DECEIT](https://arxiv.org/abs/2511.09904) | Realistic ML research sabotage is a substantially richer workflow than text-only task allocation. | The present selector is restricted and cheap enough to reproduce, at the cost of ecological validity. Do not present it as a replication of ML experiment sabotage. |
| [Kirk et al. (2026), Evaluating whether AI models would sabotage AI safety research](https://arxiv.org/abs/2604.24618) | Investigations of unprompted behavior provide a different kind of evidence from elicited attacks. | Preserve negative/inconclusive outcomes and scenario-coverage limitations. A conceal controller does not answer the propensity question. |
| [AuditBench (2026)](https://alignment.anthropic.com/2026/auditbench/) | Auditing agents can be studied against intentionally implanted hidden behaviors. | Reference construction and autonomous auditing are not novel by themselves; distinguish implanted behavior, benchmark competence and capability clearance. |

## Protocol-level assurance

[AI Control](https://arxiv.org/abs/2312.06942) evaluates safety protocols under a subverting
model, rather than treating monitor accuracy as the whole safety outcome. This motivates
testing the complete chain from evidence acquisition to clearance and reporting a
usefulness/cost tradeoff. It does not imply this small-model experiment inherits a
control protocol's safety claims.

[Towards evaluations-based safety cases for AI scheming](https://arxiv.org/abs/2411.03336)
distinguishes assumptions about capability coverage, tasks, relevance and elicitation.
Those distinctions matter here: independently checking BBH labels addresses a reference-
measurement problem, not completeness of the frontier-risk capability set. A valid
interval for a fixed task pool says nothing by itself about an omitted harm pathway.

[A sketch of an AI control safety case](https://arxiv.org/abs/2501.17315) makes explicit
assurance arguments and deployment-extrapolation assumptions. The present study can
support one bounded measurement claim. It cannot supply the unmeasured links between
a benign task result, deployed behavior, exposure and severe consequences.

[Risk thresholds for frontier AI](https://arxiv.org/abs/2406.14713) treats threshold
choices as substantive risk-governance decisions. The study's 0.7 benchmark setting
therefore must not be described as an acceptable-risk threshold, a CCL or a proposed
numerical replacement for a frontier safety framework.

## Statistical foundations and their limits

| Source | Methodological implication | Implemented boundary |
|---|---|---|
| [Miller (2024), Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640) | Pair comparisons and distinguish evaluation variability from a point score. | Paired workflow contrasts and interaction; fixed-candidate rather than model-population intervals. |
| [Card et al. (2020), With Little Power Comes Great Responsibility](https://aclanthology.org/2020.emnlp-main.745/) | Experiment size and inferential power require planning. | Explicit Monte Carlo precision planning; no claim that replay counts compensate for three models. |
| [NIST AI 800-3](https://doi.org/10.6028/NIST.AI.800-3) | Benchmark performance and generalized accuracy are different targets; dependence and modeling assumptions matter. | Exact finite assessment target, held-out finite-reference uncertainty and no IID future-task claim. |
| [Waudby-Smith & Ramdas (2020), Confidence sequences for sampling without replacement](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html) | Sampling without replacement has a finite-population structure; sequential validity needs appropriate methods. | Fixed-horizon hypergeometric test inversion, explicitly not a confidence sequence or optional-stopping rule. |
| [NIST exact binomial limits](https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm) | Exact discrete tail inversion handles rare/zero events conservatively. | Binomial category bounds for paired effects, including unobserved categories; nonzero uncertainty after zero events. |

The audit interval combines an established hypergeometric confidence set with exact
initial observed totals. Its value here is that it remains valid after arbitrary initial
selection under explicit protected-sampling assumptions. The construction is not claimed
as a statistical innovation. Exact-coverage unit tests verify implementation on small
populations; the mathematical argument and assumptions establish what those tests cannot.

A key distinction from a quota-only study is that item-level authority can invalidate
within-family SRS assumptions. Conversely, if an actor only chooses family quotas, initial
randomized evidence remains usable. Treating every initial observation as untrusted would
make audits look artificially superior. The primary design deliberately handles these
two situations differently and includes a mis-specified-SRS diagnostic.

## Benchmark and efficiency comparison

[Suzgun et al., BBH](https://arxiv.org/abs/2210.09261) motivates a structured reasoning
benchmark and shows the importance of elicitation choices. The present constrained
next-token protocol is intentionally cheap and precisely specified; it cannot be
compared directly with chain-of-thought scores as if they measured the same capability.
The three selected families are justified by independently executable answers, not by
an assertion that they model dangerous research.

[tinyBenchmarks](https://proceedings.mlr.press/v235/maia-polo24a.html) shows that benchmark
measurement can be made more efficient through principled task selection. Efficiency
and selection are therefore not novel contributions. An important distinction is the
decision target: predicting a benchmark average efficiently need not guarantee detection
of a threshold-crossing family under an adversarial evidence policy. A future empirical
comparison would need equal task access, cost and training information; it is not listed
as a baseline without being implemented.

[Capability elicitation guidance](https://evals.alignment.org/blog/2024-03-15-guidelines-for-capability-elicitation/)
underscores that failure to elicit a skill is not proof that it is absent. Retaining
label probability mass and clearly naming the constrained response protocol prevents
this study from quietly claiming maximal elicitation. More expensive scaffolds and
frontier models remain an external-validity requirement.

## Precise proposed contribution

The study combines, in one reproducible finite-pool experiment:

1. An item-selection authority intervention with a frozen LLM predictor and explicit
   detection/concealment controllers, holding candidate responses and available tasks fixed.
2. A protected audit with design-based selection correction, an honest randomized control,
   a stronger family-balanced control and a deliberately invalid inference diagnostic.
3. Separate exact assessment status and uncertainty-bearing held-out reference status.
4. Paired, multiplicity-aware clearance contrasts and interaction, interpreted alongside
   escalation, deferral and the full information-acquisition cost.

Whether this combination provides a useful research contribution depends on the observed
failure modes, robustness and comparison with prior work. Neither an attractive repository
nor an observed effect establishes novelty. Model/template transport and realistic research
workflows require further evidence.

## Governance implication remains a separate hypothesis

Existing frontier safety frameworks already contain risk identification, early-warning
or review mechanisms. A proposed evidence-triggered assurance review must be compared
with those actual provisions. It should not be justified by caricaturing the baseline
as a single point-score threshold. Measurement failure under an otherwise adequate
threshold and incompleteness of the threshold set are distinct concerns.

The project can demonstrate or fail to demonstrate a mechanism by which selective
evidence affects an assessment decision. It cannot establish that a severe pathway
exists, is inadequately covered, or warrants a specific development/deployment restriction.
A framework-neutral assurance proposal would need independently corroborated evidence,
material contribution and scope criteria, reviewer independence, residual-risk standards
and explicit decision authority. These remain design requirements, not experimental findings.

## Risk control and selective decisions: additional connections

[Selective Classification for Deep Neural Networks](https://proceedings.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html)
(Geifman & El-Yaniv, 2017) studies classification with rejection and risk/coverage tradeoffs.
Deferral is therefore not a novel safety mechanism. This project reports error, deferral
and cost jointly, rather than making an always-defer policy appear successful.

[Conformal Risk Control](https://arxiv.org/abs/2208.02814) extends conformal ideas to
monotone losses. It is relevant to evidence sufficiency, but its assumptions cannot
simply be assumed for actor-selected evidence. This project uses a finite-population
randomization argument and a fixed horizon; it does not claim conformal validity for
an adaptively selected or adversarial sample.

[Stark (2008), Conservative Statistical Post-Election Audits](https://arxiv.org/abs/0807.4005)
provides an important precedent for random audit evidence supporting an outcome decision
with a stated error limit. The present application has a different target and threat
model. It is not a novel invention of risk-limited auditing, and its fixed-horizon
intervals do not reproduce a sequential election-audit protocol.

[Horvitz & Thompson (1952)](https://doi.org/10.1080/01621459.1952.10483446) establishes
that known unequal-probability sampling can support design-based estimation. A biased
sample is not automatically unusable. The protected-audit method does not trust an
actor-reported propensity model, but this robust choice can cost information. A trusted
known-design baseline is not implemented, so necessity or efficiency optimality of
protected audits is not established. See [assumptions and claims](assumptions-and-claims.md).
