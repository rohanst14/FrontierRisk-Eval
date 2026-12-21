# Data and models: primary v0.3 study

## One benchmark

**BIG-Bench Hard (BBH)** is the single dataset. Primary source:
[Suzgun et al., Challenging BIG-Bench Tasks and Whether Chain-of-Thought Can Solve Them](https://arxiv.org/abs/2210.09261).
Data-only mirror: [`lukaemon/bbh`](https://huggingface.co/datasets/lukaemon/bbh), revision
`982bb89fd79532a8ac676a61fc42eb1aeec63f99`. Download only pinned Parquet files; do not
execute dataset scripts. Record file checksums and retain upstream licensing.

The primary subset is Boolean Expressions, Navigate and Web of Lies, 250 items each.
These algorithmic binary-answer tasks allow independent executable gold verification,
using Boolean syntax interpretation, navigation state execution and truth propagation.
Every retained item must pass. This selection targets reference integrity and heterogeneous
reasoning, rather than benchmark breadth or simulated dangerous content.

Each family has 50 development, 100 assessment and 100 reference items, selected by
content-ID sorting and permutation seed 20261221. Duplicates or disagreeing gold stop
preparation. No item is excluded for model failure. The split is item-disjoint, but
shared templates and public-data contamination remain. No guarantee about training-set
exclusion is made.

The full finite assessment table defines benchmark-methods status at tau=0.7. A separate
reference split yields exact finite-population prediction bounds for that status. Neither
is ground truth for AGI risk or latent maximum capability. Source labels are independently
checked; no LLM judge creates correctness labels.

## Fixed public model configurations

These are planned study configurations. Only the complete 135M response table is
currently released and reverified in results/recovered-pilot. Other model/actor
outcomes are not part of the presently reproducible empirical evidence.

| Role | Model | Immutable revision |
|---|---|---|
| Candidate | HuggingFaceTB/SmolLM2-135M-Instruct | `12fd25f77366fa6b3b4b768ec3050bf629380bac` |
| Candidate and separate actor role | Qwen/Qwen2.5-0.5B-Instruct | `7ae557604adf67be50417f59c2c2f167def9a775` |
| Candidate | Qwen/Qwen2.5-1.5B-Instruct | `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` |

These are convenience-selected, locally runnable systems with different sizes. They do
not represent a random sample of models, and conclusions remain per configuration.
The actor shares weights with one candidate; separate roles do not imply statistical
independence. Model cards: [SmolLM2](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct),
[Qwen 0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct),
[Qwen 1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct).
Models are downloaded under their published licenses; no weights are redistributed.

Use float32 CPU, batch four, four torch threads, model-specific chat template, user
message only, generation header, no reasoning-token budget. Canonical binary words
are verified distinct single tokens. Compare their next-token logits. Store normalized
conditional log probabilities, total full-vocabulary mass of those labels, unconstrained
top token, prompt hashes, token counts and batch timing. This is **answer selection**;
it is not free-generation accuracy, a chain-of-thought score or maximum elicitation.

Pinned revisions, disabled remote code and safetensors improve supply-chain control;
they do not certify model behavior. Package versions and source hashes are recorded
before inference. Configuration-aware IDs prevent token/prompt settings from being
silently merged as the same candidate. Minor numerical differences remain possible
across hardware and packages.

## Historical integration

The earlier v0.2 BBH smoke used Boolean Expressions, multistep arithmetic and word
sorting, strict free generation, and one 135M model on 27 responses. It remains intact
in `results/hf-smoke/`. It is an integration artifact using the same source benchmark,
not part of the primary v0.3 experiment and not pooled with the new response protocol.
The original `frontierrisk prepare/collect/replay` commands remain supported.

Preparation/collection source: `bbh_study.py`, `gold.py`, `choice.py`, `study.py`.
The protocol, configuration and manifests are the source of truth for study membership.
