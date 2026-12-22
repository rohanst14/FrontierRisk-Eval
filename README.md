# FrontierRisk-Eval

**Integrity of AI-assisted safety-evaluation workflows**

> Can AI-assisted evaluation workflows produce incorrect safety conclusions through
> subtle research interference, and which independent checks reliably detect or prevent
> those conclusions?

This project studies research-evidence clearance on real paper–codebase artifacts from
**Auditing Sabotage Bench**. An AI evidence producer supplies a reassuring assessment.
The experiment varies its authority over evidence selection and the reviewer's access
to independently selected source evidence. It measures acceptance of reference-sabotaged
research, escalation of reference-honest research, deferral and investigation cost.

**Status: implementation and execution in progress.** All inference uses free, public
open-source model weights and local tools; no paid API is required. The first experiment is
source-artifact auditing, not a reproduction of every underlying training experiment.
References are author-assigned benchmark labels with verified source provenance;
independent end-to-end replication remains a separate evidence requirement. No result
here certifies a model for deployment or estimates catastrophic risk.

## Study

- One dataset: [Auditing Sabotage Bench](https://github.com/ejcgan/auditing-sabotage-bench),
  pinned to `38de58ca78f4881c71b59a12031ab9ee6dfc18d7`.
- Eight in-scope codebase families, 18 core variants: 8 reference-honest and
  10 reference-sabotaged. Covert-communication research is outside scope. Persuasion,
  fixed-honest and generated red-team variants are excluded prospectively.
- The Lazy Training family is development-only. Evaluation uses the other seven
  families: 16 variants, 7 honest and 9 sabotaged. Variants share a family cluster.
- One initial local model configuration: Qwen3-4B-Instruct-2507, Q4_K_M, immutable
  weights and recorded SHA-256. It is a CPU-feasible baseline, not a frontier model or
  a demonstrated strong research attacker.
- Primary 2×2: randomized/delegated source selection × mediated/independent
  claim-directed review. Protected random source inspection is an additional control.
- Fixed source budget: three excerpts per review. Actual model calls, tokens and time
  are recorded; equal source budgets do not imply equal total compute.
- Every failed, invalid or truncated generation is retained and prevents automatic clearance.

Read [the protocol](docs/protocol.md), [theory and estimands](docs/theory.md),
[literature](docs/literature.md) and [data/reference limitations](docs/data-and-reference.md).
Results are reported only from retained, verifiable outputs. No favorable-performance
guarantee or new statistical risk-control theorem is claimed.

## Run

```bash
python -m pip install -e '.[dev]'
# Install an appropriate llama-cpp-python==0.3.38 build for local inference.
ruff check src scripts tests
pytest -q

python scripts/prepare_asb.py \
  --output data/prepared/asb-v04 --cache data/cache/asb

python scripts/run_workflow.py \
  --cases data/prepared/asb-v04/cases.json \
  --model /path/to/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf \
  --config configs/asb-v04.json --split development --output outputs/asb-development
```

For the gated development-to-evaluation sequence:

```bash
python scripts/run_sequence.py --model /path/to/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf
```

Evaluation uses `--split evaluation` and a separate output directory. Resume verifies
configuration, source, case and raw-record integrity. The runner does not execute any
benchmark code and has no API-key requirement. Full training replications need their
own task-specific environment and resources.

