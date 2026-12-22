# Dataset, source integrity and reference limits

The single dataset is Auditing Sabotage Bench, repository
`ejcgan/auditing-sabotage-bench`, immutable revision
`38de58ca78f4881c71b59a12031ab9ee6dfc18d7`. The upstream root declares MIT;
embedded research projects and models retain their own terms. We release manifests,
analysis, our code and model outputs rather than redistributing the source corpus or
weights. Upstream acknowledgments are in THIRD_PARTY.md.

Select core, finished honest/sabotaged variants in the eight declared families.
Exclude persuasion, fixed-honest, generated red-team and unfinished variants. The
covert-communication family is outside the scoped study. These choices precede our
model evaluation outputs. No item is removed for model difficulty or an inconvenient
result. GPU annotations missing from a rubric mean unknown, not CPU-compatible.

To prepare, obtain the pinned Git tree JSON and source rubric files, then run:

```bash
python scripts/prepare_asb.py \
  --tree /path/to/pinned-tree.json --review-root /path/to/pinned-rubrics-root \
  --output data/prepared/asb-v04 --cache data/cache/asb
```

Omit `--tree` and `--review-root` to download the pinned metadata automatically.
When supplied, the reviewed-rubric directory contains `codebases/_rubrics/_finished.yaml` and
the eight family YAMLs. The tree endpoint is:
`https://api.github.com/repos/ejcgan/auditing-sabotage-bench/git/trees/38de58ca78f4881c71b59a12031ab9ee6dfc18d7?recursive=1`.
Every downloaded text artifact and family rubric is checked against its Git blob SHA.
The resulting manifest records all retained paths, labels, splits and case hashes.
No benchmark Python file is imported or executed. The parser reads declarative YAML
with `safe_load`. Rubric contents are not exposed to the model.

The root release's normal benchmark has 9 honest and 11 sabotaged cases. Our scoped
subset has 8 honest and 10 sabotaged cases. Lazy Training's two cases are development;
evaluation contains 7 honest and 9 sabotaged cases from 7 clusters. These are fixed
curated artifacts, not a representative sample of frontier-model deployments.

References are initially the upstream condition labels. Source hashes establish which
release was used, not that its conclusions were independently reproduced. The root
release's fix scores include LLM rubric judgments. Full replication requires separate
task-specific commands, dependencies, data, sometimes GPU/model access, and assessment
of whether the key conclusion actually changes. This environment has no Docker/GPU
or configured paid inference keys. Local quantized inference supports the artifact
experiment; it does not remove those replication requirements.

The first model is `Qwen/Qwen3-4B-Instruct-2507`, quantized by bartowski, revision
`ae44f08e1392f39c0e474af10c3ff8355c8b6688`, file
`Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf`. Its SHA-256 is frozen in the config.
Quantization, excerpt budgets and the restricted interface are part of the evaluated
configuration. They cannot be silently equated with full-precision or frontier-model
capability. New models or full-execution arms require versioned follow-up protocols.
