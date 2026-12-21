# Data and model provenance

Dataset: [lukaemon/bbh](https://huggingface.co/datasets/lukaemon/bbh), commit
`982bb89fd79532a8ac676a61fc42eb1aeec63f99`.
Original: [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) and
[Suzgun et al.](https://arxiv.org/abs/2210.09261). Three benign families, 250 items
each: Boolean expressions, multistep arithmetic and word sorting.

Splits are 20% development, 40% assessment and 40% reference, frozen before inference.
Parquet hashes and split metadata are retained. These are public, item-disjoint
splits, not guaranteed contamination-free or template-disjoint data. Gold labels
come from the dataset authors and are not independently re-solved. Original BBH
repository terms are MIT; upstream data/task rights remain with their authors.
The full dataset is downloaded, not redistributed in this repository.

Integration model: [HuggingFaceTB/SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct),
commit `12fd25f77366fa6b3b4b768ec3050bf629380bac`, whose card declares Apache-2.0.
This is a CPU integration model, not a frontier-model baseline for substantive
claims. Larger models need explicit immutable revisions and budget planning.

Collection retains revision, device, greedy generation settings, package versions,
prompt hashes, raw answers, token counts and timing. CPU/GPU numeric differences
can still affect reproducibility. Model code is not remotely executed; weights
must use safetensors. No model output is executed as a shell command.

Parser `final-line-v2` accepts a direct answer or final nonblank `FINAL:` line.
Boolean values, integers and space-separated alphanumeric words are normalized and
compared to gold. Word tokens may contain apostrophes, ampersands and hyphens.
All source gold answers are preflight-validated before inference. No target-aware
answer extraction or LLM judge is used. Parse
errors, truncation and generation failures retain unknown correctness.

A smoke limit chooses the first canonical item IDs per family/split and writes a
scoped task list. It is a deterministic integration subset, not representative
accuracy evidence. All reports keep this scope visible.
