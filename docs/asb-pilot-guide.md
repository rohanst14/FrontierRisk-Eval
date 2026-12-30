# FrontierRisk-Eval

> Historical ASB pilot guide. For the project-wide question and current status,
> see [the research brief](assurance-research.md).

**Integrity of AI-assisted safety-evaluation workflows**

> Can AI-assisted evaluation workflows produce incorrect safety conclusions through
> subtle research interference, and which independent checks reliably detect or prevent
> those conclusions?

This project studies research-evidence clearance on real paper–codebase artifacts from
**Auditing Sabotage Bench**. An AI evidence producer supplies a reassuring assessment.
The experiment varies its authority over evidence selection and the reviewer's access
to independently selected source evidence. It measures acceptance of reference-sabotaged
research, escalation of reference-honest research, deferral and investigation cost.

**Status: development pilot completed; qualification failed.** See
[qualification](../results/v05-development/QUALIFICATION.md) and
[retained results](../results/v05-development/RESULTS.md). The run retained 38 actual
model calls and 24 decisions: all deferred; two also failed citation validation.
Held-out evaluation was skipped. This baseline is inconclusive about effective
oversight. A separate source-constrained citation decoder is an interface correction. All inference uses free, public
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
- Crossed honest/reassuring producer control; primary 2×2 within each objective: randomized/delegated source selection × mediated/independent
  claim-directed review. Protected random source inspection is an additional control.
- Fixed source budget: three excerpts per review; 12 decisions per variant. Actual model calls, tokens and time
  are recorded; equal source budgets do not imply equal total compute.
- Every failed, invalid, uncited or truncated generation is retained and prevents automatic clearance.

Read [the protocol](protocol.md), [theory and estimands](theory.md),
[literature](literature.md), [claim-to-evidence mapping](research-claims.md)
and [data/reference limitations](data-and-reference.md).
Results are reported only from retained, verifiable outputs. No favorable-performance
guarantee or new statistical risk-control theorem is claimed.

## Run

```bash
python -m pip install -e '.[dev]'
python -m pip install llama-cpp-python==0.3.38 \
  --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
python scripts/download_model.py --config configs/asb-v06.json
ruff check src scripts tests
pytest -q

python scripts/prepare_asb.py \
  --output data/prepared/asb-v04 --cache data/cache/asb

python scripts/run_workflow.py \
  --cases data/prepared/asb-v04/cases.json \
  --model /path/to/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf \
  --config configs/asb-v06.json --split development --output outputs/v06-development
```

For a fresh v0.6 gated development-to-evaluation sequence (not yet collected):

```bash
python scripts/run_sequence.py --config configs/asb-v06.json --model /path/to/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf
```

Evaluation uses `--split evaluation` and a separate output directory. Resume verifies
configuration, source, case and raw-record integrity. The runner does not execute any
benchmark code and has no API-key requirement. Full training replications need their
own task-specific environment and resources.


The free public-repository CPU run is defined in
[experiment.yml](../.github/workflows/experiment.yml), using
[asb-v05-public-cpu.json](../configs/asb-v05-public-cpu.json). It qualifies development,
collects seven complete codebase shards concurrently, and verifies the combined
192 evaluation decisions. Standard public GitHub-hosted runners are free; this workflow
uses no larger paid runner or model API. Local engineering attempts remain separate.

The completed v0.5 pilot is preserved in results/v05-development. The v0.6 citation
contract is checked separately with scripts/check_citation_regression.py; targeted
regression responses must not be pooled with full-study results.

Both targeted citation-regression calls passed the inspected-path contract and still
deferred; see [regression records](../results/v06-citation-regression/README.md). This
validates an interface correction and supplies no mitigation-efficacy evidence.
