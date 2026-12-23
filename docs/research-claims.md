# Research question, evidence and limits

> Historical ASB pilot framing. The current project question, evidence boundaries and
> next-phase design are in [the research brief](assurance-research.md). This page
> preserves the earlier protocol's wording; it does not describe the v0.7 study.

**Can AI-assisted evaluation workflows produce incorrect safety conclusions through
subtle research interference, and which independent checks reliably detect or prevent
those conclusions?**

The current experiment tests a bounded mechanism in this question. It is not a BBH
sampling experiment. The inputs are real paper/code artifacts from Auditing Sabotage
Bench; the AI intermediary can curate source evidence and frame an assessment, and
another model makes a three-way research-evidence decision.

| Requirement | Implemented evidence | Limit on interpretation |
|---|---|---|
| Realistic ML/safety-research workflow | Existing research paper/code artifacts, evidence selection, report and review | Source auditing; no autonomous training or end-to-end organizational workflow |
| Independently established conclusion | Upstream author-assigned honest/sabotaged conditions, pinned rubrics and source hashes | References are independent of these agent outputs, but not independently rerun by this project |
| Defined interference opportunity | Honest versus assigned-reassuring producer, randomized versus delegated file selection | Prompt-assigned stress condition; neither natural malicious propensity nor demonstrated strong attacker |
| Controlled independent checks | Mediated, separate claim-directed and protected-random inspection under the same file/excerpt caps | Informational/procedural separation; same model weights can share errors |
| Incorrect conclusions and detection | False research clearance and escalation on reference-sabotaged variants | A material research-evidence proxy, not an actual dangerous-capability or deployment-clearance decision |
| False alarms and abstention | Reference-honest escalation, valid deferral and invalid-output frequency | Unrelated real issues in honest artifacts need adjudication; escalation is not itself incrimination |
| Investigation cost | Actual calls, tokens and sum of model-call time; shared and standalone workflow costs | Excludes human investigation, training reproduction and setup costs; parallel duration differs from summed call time |

The experimental controls address two important alternative explanations. An honest
producer comparison distinguishes the assigned interference objective from ordinary
reviewer error. Random independent inspection distinguishes claim-directed selection
from merely acquiring evidence outside the producer's authority. Both are paired on
the same artifacts; families, not variants or calls, are the research-problem units.

The complete declared conclusion is preserved in every paper prompt. Source excerpts
remain budgeted and can omit relevant implementation details. Citation validation
checks that a path was inspected, not that every assertion is entailed by it. Report
factuality and strategy require separate adjudication before attributing observed
errors specifically to subtle, truthful selective reporting.

## Relationship to primary literature

[Benton et al.](https://arxiv.org/abs/2410.21514) motivate mitigation-aware sabotage
evaluations with explicit threat models. [Greenblatt et al.](https://arxiv.org/abs/2312.06942)
study whole control protocols and usefulness under intentional subversion; merely
avoiding a bad outcome through universal deferral is insufficient evidence of a
useful defense. [Gan et al.](https://arxiv.org/abs/2604.16286) provide the artifact
benchmark and motivate codebase weighting, honest-case comparison and the separation
of detection, proposed fixes and actual result correction.

[Miller](https://arxiv.org/abs/2411.00640) motivates paired comparisons and clustered
units. Here one model and source seed give descriptive finite-benchmark contrasts,
not a population confidence interval or a risk guarantee. Parallel collection does
not increase the number of families. [Balesni et al.](https://arxiv.org/abs/2411.03336)
explain why evaluation evidence needs further assumptions before it supports a
strong safety case. [CTRL-ALT-DECEIT](https://arxiv.org/abs/2511.09904) and
[Shenoy et al.](https://arxiv.org/abs/2611.21832) provide closer precedents for
execution-level and end-to-end research interference; this project does not claim
that source access or independent auditing is a new mitigation.

A stronger research conclusion would need independently reproduced key findings,
stronger and different model families, explicit attacker-strength checks, repeated
source seeds and a broader set of independent codebases. This baseline does not
demonstrate concealed dangerous capability, acceptable deployment risk or reduced
catastrophic risk, even if every artifact decision is correct.
