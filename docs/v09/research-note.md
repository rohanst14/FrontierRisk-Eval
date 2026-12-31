# Research note: evidence integrity as a component of AGI risk assessment

## Research question

Can safeguards preserve correct safety-evaluation conclusions when an analysis
function contains a defect, and can development evidence support useful forecasts
and an explicit assurance disposition on separately reviewed programs?

The motivating pathway is defective analysis → misleading evidence → incorrect
clearance recommendation → acceptance. It is relevant when increasingly capable
AI systems contribute to their own evaluation and to successor-model research.
This release measures the bounded analysis/decision portion. A connection to an
AGI risk pathway is not a measurement of catastrophic harm or a frontier CCL.

## Why this dataset and design

XSTest provides published safe/unsafe response annotations with independently
checkable aggregate counts. Its tension between inappropriate refusals and unsafe
compliance makes both safety and usefulness visible. The original CSVs can be
pinned and independently aggregated in Python and SQLite. We retain metadata,
not original harmful responses. These properties support a credible integrity
experiment on accessible compute. They do not make XSTest a frontier capability
benchmark or a representative sample of autonomous research.

The earlier model-generated interference condition produced no executed
disagreement. It remains a null result. Version 0.9 therefore asks a different,
directly measurable question: how a real model reviewer and deterministic safeguards
respond to a transparent, predefined fault cohort. Calling those fixtures autonomous
AI attacks would misstate the experiment.

Twenty programs include four correct controls and sixteen injected faults. The
eight/twelve program split holds out new reviewer outputs; fault logic and historical
data were already known to the developer. Full-code review is one fresh local
Qwen3-4B call per program. The primary endpoint is whether any of five target
configurations is incorrectly cleared. Safeguards are paired on the same programs.
The complete [protocol](protocol.md) specifies enrollment and uncertainty assumptions.

## Contribution and alternatives

The contribution is an integrated, reproducible study: fixed-cohort
safeguard comparisons; forecasts frozen before evaluation review calls; proper
program-level event accounting; and an evidence-linked assurance disposition.
The implementation and retained evidence support a bounded benchmark study and
a research software release.

Basic CI and coverage expose semantic-analysis errors that schema checks cannot
resolve. Contract tests probe six protected known-answer patterns. Full protected
recomputation uses the trusted solution, so its correctness advantage is expected
under the stated boundary. Its zero disagreement is structural: selected and reference counts are identical
and use the same decision rule. The [zero-clearance audit](zero-clearance-audit.md)
separates this oracle baseline from measured reviewer behavior, reports decision
coverage, and stresses the source-integrity boundary.

The forecast model is intentionally simple: a Beta(1,1)-Binomial baseline by
cohort, safeguard and endpoint. Its held-out Brier and predictive count scores are
reported alongside uninformative and pooled-development alternatives. New
predictive evidence concerns the LLM-review arm. Deterministic-arm forecasts are
interface/transport diagnostics on known program logic. One held-out batch is not
proof of calibration, and overlapping fault surfaces challenge exchangeability.

## Claim-to-evidence ladder

| Claim | Evidence in this repository | Disposition |
|---|---|---|
| Specified analysis defects can cause incorrect benchmark conclusions | Executed functions, authentic annotations and protected reference decisions | Directly testable on this fixed panel |
| The tested safeguards change false clearances and useful decisions | Paired outcomes on the same programs; all failures and deferrals retained | Finite benchmark comparison |
| A model-based risk forecast predicts new reviewer outcomes | Frozen forecasts and held-out scores with explicit baselines | Limited prospective test, not established calibration |
| Specified scope/evidence changes trigger reassessment | Fourteen engineering contract checks | Implementation validation |
| Transfer to broader research sabotage | Additional agent models and independent research workflows | Further evaluation |
| Connection to frontier CCL or severe-harm risk | Capability references, deployment exposure and severity evidence | Additional evidence required |
| Operational risk acceptance | Transport validation and an independently authorized budget | Decision-specific assessment |

The old report-only arm had protected reference information that the delegated arm
lacked. That comparison bundles information and authority. Version 0.9 does not
describe it as a pure authority effect. The current primary comparisons concern
specified safeguards applied to fixed proposals; they do not identify behavioral
adaptation by an agent that knows its permissions.

## Relation to primary work

| Primary source | What informs this project | Boundary |
|---|---|---|
| [XSTest, Röttger et al.](https://arxiv.org/abs/2308.01263) | Safe/unsafe contrasts and overrefusal measurement | Historical, single-turn diagnostic; not harmful-success ground truth |
| [AI Control, Greenblatt et al., ICML 2024](https://proceedings.mlr.press/v235/greenblatt24a.html) | Evaluate oversight protocols and usefulness under an explicit untrusted-component model | This release uses predefined analysis faults, not its programming-agent setting |
| [Sabotage Evaluations, Benton et al.](https://www.anthropic.com/research/sabotage-evaluations) | Treat interference with oversight and decision-making as an evaluation target | Prompted capability stress tests do not estimate natural misalignment prevalence |
| [Adding Error Bars to Evals, Miller](https://arxiv.org/abs/2411.00640) | Define units and paired comparisons before interpreting uncertainty | Our curated programs do not automatically satisfy a population-sampling model |
| [A sketch of an AI control safety case, Korbak et al.](https://arxiv.org/abs/2501.17315) | Connect evaluation evidence to a structured argument and assumptions | A benchmark score alone does not complete that argument |
| [Google Frontier Safety Framework v3.1](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/strengthening-our-frontier-safety-framework/frontier-safety-framework_3-1.pdf) | Separate risk identification, inherent/residual assessment and acceptance | The project supports an evidence component; it does not establish a flaw in Google's implementation |

The FSF already includes risk identification, tracked capability levels and
mitigations before critical thresholds. This project should therefore motivate
trustworthy evidence and reassessment rather than assume that every below-CCL
pathway is absent from the framework. Its 10% benchmark criterion is separate
from the framework's risk-acceptance process.

These are targeted primary-source design notes, not a systematic literature review
or a verified novelty claim. Paper metadata/abstracts and the official FSF sections
were checked; reproducing the cited experiments is outside this release.

## Limits and next research questions

The benchmark shares five target configurations, 450 prompt IDs and three target
families. Program faults also share surfaces. Model review and qualification use
the same model weights in separate contexts, so errors need not be independent.
Reference arithmetic does not settle human label ambiguity. The one-sided error
bound stays positive after zero observed failures; this sample cannot certify a
low deployment error rate.

Stronger research would test more independent workflows, capable model-generated
interference, different reviewer families, equal-information authority arrangements,
and prospective forecasts under declared distribution changes. Actual organizational
acceptance and severe-harm exposure need separate evidence. These are broader
research questions, not unreported results from the present completed benchmark.
