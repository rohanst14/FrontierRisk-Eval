# Literature and design consequences

> Historical literature notes for the ASB pilot. The current research direction and
> additional assurance and risk-modeling references are in
> [the research brief](assurance-research.md). The earlier proposed increment below
> is not the current project-level novelty claim.

This is a targeted primary-source review, not an exhaustive systematic review.

| Source | Design consequence |
|---|---|
| [Gan et al., Auditing Sabotage Bench (2026)](https://arxiv.org/abs/2604.16286) | Real research artifacts; weight by codebase; distinguish detecting a flaw, proposing a rubric-compatible fix and actually reproducing a corrected result. The benchmark's small size, single human attacker and public-paper memorization limit transport. |
| [Benton et al., Sabotage Evaluations for Frontier Models (2024)](https://arxiv.org/abs/2410.21514) | Assigned interference is a capability stress condition; no inference about natural propensity. Threats and oversight interference are prior work. |
| [Greenblatt et al., AI Control (2023/2024)](https://arxiv.org/abs/2312.06942) | Evaluate complete protocols, usefulness and costs under a specified untrusted component. Same-model independent roles need explicit trust limits. |
| [Ward et al., CTRL-ALT-DECEIT (2025)](https://arxiv.org/abs/2511.09904) | More realistic automated ML R&D sabotage exists. Retain invalid attempts and distinguish our artifact-mediation interface from autonomous research execution. |
| [Balesni et al., Towards evaluations-based safety cases for AI scheming (2024)](https://arxiv.org/abs/2411.03336) | Measurement evidence supports a component of a safety argument, with elicitation and transport assumptions. It does not by itself justify deployment. |
| [Miller, Adding Error Bars to Evals (2024)](https://arxiv.org/abs/2411.00640) | Define units and paired estimands; avoid treating repeated runs as new research problems. |
| [Shenoy et al., Auditors Struggle to Catch Sabotage in End-to-End Transcripts of AI Safety Research (2026)](https://arxiv.org/abs/2611.21832) | Auditing long research workflows has existing empirical work; false-positive tradeoffs and task clustering matter. |

The upstream benchmark already compares paper-only, code-reading and experimental
access. We therefore do not claim access to code is a new mitigation. The proposed
increment is to intervene on AI-mediated source selection and compare independent
claim-directed inspection with both mediated and protected-random evidence at a fixed
source budget, while measuring three-way clearance and overhead. A full novelty claim
requires observed results and checking the closest protocol comparisons.

Primary papers checked on 22 December 2026: ASB v2 Sections 2.1–2.3 and 5.3;
Sabotage Evaluations v1 introduction/threat-model and mitigation-aware design;
AI Control v5 protocol, usefulness and honest-policy comparisons; Miller v1 clustered
questions and paired comparisons; CTRL-ALT-DECEIT v2 and Shenoy et al. v2 abstracts.
The added honest-producer control addresses a design gap: producer-assigned reassurance
alone cannot establish an incremental effect of interference over ordinary model error.
Existing work motivates this comparison; it does not validate this model's strength.
