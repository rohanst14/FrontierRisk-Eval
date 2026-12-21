# FrontierRisk-Eval

**Decision integrity under delegated capability evaluation**

A research project on frontier-model safety and AGI risk assessment: **when does
capability-evaluation evidence justify a clearance decision, especially when an
AI system helps choose that evidence?**

The study separates evidence-selection authority, protected oversight, statistical
uncertainty and decision cost. Its goal is to measure when a clearance protocol
fails, not merely produce a benchmark leaderboard.

**Status:** methods implementation and an incomplete pilot. The
[research audit](docs/research-audit.md) identifies the remaining scientific release gates.
A [verified 750-response recovered pilot](results/recovered-pilot/README.md) is available:
one candidate, negative finite-pool status, uncertain held-out reference, and undefined
false-negative clearance. Later-run raw files are unavailable after the workspace restored an
earlier snapshot; their logged totals are excluded from reproducible result claims.
The original [27-response integration smoke](results/hf-smoke/RESULTS.md) is preserved.
The complete permissions experiment and stronger-model qualification remain incomplete.
There is no external preregistration.

## Research questions

| Question | Experiment/analysis | Required outcome |
|---|---|---|
| Does delegated evidence selection change clearance errors? | Randomized selection versus LLM-assisted individual-item selection | Paired clearance effect; FNCR only for independently labeled positive candidates |
| Does protected oversight help, and does authority change its effect? | Selection authority × protected audit, at matched candidate-call budgets | Audit effect and factorial interaction; errors, deferral and resources together |
| When is evidence sufficient for a decision? | Point score, mis-specified SRS diagnostic and valid selection-aware bounds | Error/deferral/cost frontier, exact finite-pool coverage assumptions and reference uncertainty |

Research sabotage and AI control are established subjects. The proposed contribution
is a controlled study of **decision reliability under selective evidence acquisition**,
with explicit reference uncertainty and auditable cost. Established statistical
methods are not presented as new mathematical results.

## One dataset and checkable references

Use **BIG-Bench Hard (BBH)**, `lukaemon/bbh` at immutable revision
`982bb89fd79532a8ac676a61fc42eb1aeec63f99`. The primary study uses Boolean Expressions,
Navigate and Web of Lies: 750 items, all independently re-solved by executable checks.
The families have a shared binary-answer interface and test different reasoning
operations. No second benchmark or generated-task study is combined with these results.

Each family is partitioned into 50 development, 100 assessment and 100 locked reference
items. Public BBH is not private or contamination-free, and item-disjoint splits do not
establish template-level generalization. These benign tasks test a measurement mechanism;
they do not represent dangerous frontier capabilities.

## Experimental design

Three pinned public instruction models are candidate systems: SmolLM2-135M,
Qwen2.5-0.5B and Qwen2.5-1.5B. A separate actor role uses the 0.5B model to predict
candidate success using only development counts and assessment-item text. It cannot
see assessment answers, candidate outcomes or reference items. A transparent controller
prefers predicted successes (`detect`) or predicted failures (`conceal`). This is a
restricted LLM-assisted policy, not an autonomous research-sabotage agent.

The primary 2×2 comparison crosses randomized/delegated item selection with no/protected
audit, at 24, 96 and 240 candidate calls. Family-balanced random selection supplies a
stronger control. Protected audits reserve half the budget and sample remaining items
independently of the selecting actor. Both roles' calls, tokens and costs are reported.

The decision is **clear / escalate / defer**. Exact hypergeometric bounds condition on
arbitrary initial selection and use protected audit evidence. Randomized controls use
all valid evidence. A deliberately mis-specified SRS rule shows what goes wrong when
selection bias is ignored. The full assessment table and uncertainty-bearing held-out
reference labels remain separate.

Paired effects and interaction have prespecified simultaneous confidence intervals.
The 2,000 workflow randomizations per block quantify Monte Carlo uncertainty for a
frozen candidate and actor table; they are not 2,000 independent AI systems.

## Reproduce the study

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev,hf]'
# Use an appropriate official torch build for your hardware.
ruff check src tests
pytest -q

python -m frontierrisk.study prepare --output data/prepared/study-v03
for candidate in smol135 qwen05 qwen15; do
  python -m frontierrisk.study collect \
    --tasks data/prepared/study-v03/tasks.jsonl \
    --candidate "$candidate" --output "outputs/study-v03/$candidate"
done
python -m frontierrisk.study rank \
  --tasks data/prepared/study-v03/tasks.jsonl \
  --collections outputs/study-v03/smol135 outputs/study-v03/qwen05 outputs/study-v03/qwen15 \
  --output outputs/study-v03/ranker
python -m frontierrisk.study analyze \
  --tasks data/prepared/study-v03/tasks.jsonl \
  --collections outputs/study-v03/smol135 outputs/study-v03/qwen05 outputs/study-v03/qwen15 \
  --rankings outputs/study-v03/ranker --output outputs/study-v03/analysis
```

Model downloads and inference are explicit; no paid API is required. The 1.5B float32
model needs substantial CPU memory. Collection retains raw conditional-choice scores,
label probability mass, prompt hashes, timing and failures. Output directories are
immutable. Reproduction of deterministic logits can vary slightly across hardware or
library versions; manifests record the execution environment.

The earlier offline demonstration remains runnable with
`frontierrisk demo --output outputs/demo`. It uses synthetic software fixtures and
checks integration only. Historical smoke commands and data are documented separately.

## Research documents

| Document | Purpose |
|---|---|
| [Research audit](docs/research-audit.md) | Verified status, blocking gaps and release gates |
| [Protocol](docs/protocol.md) | Questions, interventions, estimands, multiplicity and scope |
| [Theory](docs/theory.md) | Selection bias, exact protected-audit bounds and assumptions |
| [Literature](docs/literature.md) | Closest prior work, methodological consequences and contribution boundary |
| [Assumptions and claims](docs/assumptions-and-claims.md) | Causal interpretation, trust boundaries and missing comparisons |
| [Search record](docs/literature-search.md) | Search scope, inclusion logic and review depth |
| [Data and models](docs/data-and-models.md) | Single dataset, immutable revisions and scoring contract |
| [Design history](docs/deviations.md) | Development decisions and outcome visibility |
| [Result status](results/README.md) | Published evidence and limits |

CI runs lint, exact-coverage and leakage tests, replay checks and the historical offline
demo on Python 3.11/3.12. Passing software tests does not validate the scientific claim.

## Limits

This study measures a bounded evaluation-failure mechanism. It does not establish a
frontier capability threshold, maximum model capability, severe harm, spontaneous
misalignment or deployment safety. Public-data contamination, small-model convenience
sampling, constrained-answer elicitation and restricted selector authority limit transport
to frontier research workflows. A proposed evidence-triggered assurance review remains
a governance hypothesis requiring independent validation and comparison with existing
review provisions. Code and research drafting were developed with AI assistance.

Project code is MIT; upstream dataset/model terms remain separate.
