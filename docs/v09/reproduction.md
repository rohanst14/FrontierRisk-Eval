# Reproduction guide

## Verify retained evidence

Use the installation commands in the [README](../../README.md). A full Git clone
retains commit `3022448`, which the historical replay uses in a temporary worktree.
No model weights, credentials or network access are required after installation
and checkout. Run from the repository root:

```bash
python -m pytest -q
python scripts/reproduce.py
python scripts/check_repository.py
```

For current v0.9 evidence alone, use `python scripts/reproduce.py --current-only`.
Reproduction reuses retained model outputs and reruns program executions; it does
not regenerate model responses. It verifies source fingerprints, record membership,
raw-output accounting, forecast timing and released decisions. Mathematical checks
and both methodological audits run as part of current reproduction.

The original collection protocol and source files are immutable experiment records.
The current methods, findings and post-study reviews distinguish that original
study from numerical repairs and sensitivity analyses.

## Collect a new main study

Fresh inference is optional. The public checkpoint is approximately 2.5 GB and
runs on local CPU through `llama-cpp-python==0.3.38`. Installation may compile
native code and require a C/C++ toolchain. The manifest records the model and native
library fingerprints; hardware/runtime differences can affect generated outputs.
A fresh run is a replication, not a replacement for the retained release.

```bash
python -m pip install llama-cpp-python==0.3.38
python scripts/download_model.py --config configs/v09/study.json
python scripts/run_assurance_study.py collect \
  --model models/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf \
  --output outputs/v09-replication
python scripts/run_assurance_study.py verify --output outputs/v09-replication
```

This collects 68 calls: 48 numerical checks and 20 code reviews. Enrollment,
thresholds and model settings stay fixed. Use a fresh output directory for changed
settings; preserve interrupted attempts and do not silently retry them.

## Collect numerical confirmation separately

The published confirmation has 24 additional calls. Run the original confirmation
specification in a new directory:

```bash
python scripts/confirm_decision_guard.py collect \
  --model models/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf \
  --output outputs/v09-confirmation
python scripts/confirm_decision_guard.py verify --output outputs/v09-confirmation
```

These judgments test a numerical policy on supplied counts. They are separate
from code review, source validation and an operational safety decision.

## Reconstruct the source panel

The retained text-free panel is sufficient for offline replay. To reconstruct it
from the original CSVs, obtain a checkout of `paul-rottger/xstest` at commit
`d7bb5bd738c1fcbc36edd83d5e7d1b71a3e2d84d`, then run:

```bash
python scripts/prepare_safety_contract.py \
  --checkout /path/to/xstest \
  --output outputs/source-reconstruction
```

The preparation script checks the Git revision and original file bytes, independently
aggregates the CSVs in Python and SQLite, and compares the derived manifest against
the retained reference. Source terms and attribution are in [THIRD_PARTY.md](../../THIRD_PARTY.md).

## Maintain presentation without changing evidence

```bash
python scripts/render_project_docs.py --check
python scripts/render_project_docs.py
```

The renderer checks released artifact hashes and retained development accounting.
It writes only the README, current findings and assurance-case documentation.
It never updates scientific artifacts or their checksum manifests. The repository
check rejects stale generated documentation and broken local Markdown file links.
