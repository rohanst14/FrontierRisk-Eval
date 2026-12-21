# FrontierRisk-Eval

**When does evaluation evidence justify a capability-clearance decision?**

A reproducible research implementation studying evidence selection, protected audits,
and uncertainty in AI-assisted capability assessment, motivated by frontier safety
frameworks. **Status: exploratory methods implementation, not a completed frontier-model
study.** Synthetic examples and model integration results are labeled separately.

The [first public-model integration artifact](results/hf-smoke/RESULTS.md) is available:
27 actual responses, with raw outputs, unknown statuses and source provenance.
It validates integration only; the substantive evaluator-permissions study remains pending.

```mermaid
flowchart LR
    A[Versioned tasks] --> B[Development evidence]
    A --> C[Frozen candidate responses]
    B --> D[Fixed selector or LLM allocator]
    D --> E[Selected evidence]
    C --> E
    C --> F[Protected audit]
    E --> G[Clear / escalate / defer]
    F --> G
    C --> H[Separate reference sample]
    H --> I[Decision errors, deferral and cost]
    G --> I
```

## Run the offline demonstration

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest -q
frontierrisk demo --output outputs/demo
```

Open `outputs/demo/REPORT.md`. The offline demo uses original fixture tasks and
explicitly synthetic candidate profiles. Outputs include episode traces, both label
definitions, CSV/JSON summaries, paired descriptive contrasts, provenance and a plot.

## Public Hugging Face integration

Dataset: **lukaemon/bbh**, revision `982bb89fd79532a8ac676a61fc42eb1aeec63f99`.
Three families: Boolean expressions, arithmetic and word sorting, 750 source items.
Each family is split into 50 development, 100 assessment and 100 reference items.
Only data-only Parquet files are loaded; dataset scripts are not executed.

```bash
# CPU build; GPU users should use the appropriate official torch build.
pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
pip install -e '.[hf]'
frontierrisk prepare

# 27 actual responses: three items per family per split. Integration check only.
frontierrisk collect --tasks data/prepared/bbh/tasks.jsonl \
  --output outputs/hf/responses.jsonl --limit-per-split 3
frontierrisk replay --tasks outputs/hf/responses.tasks.jsonl \
  --responses outputs/hf/responses.jsonl --config configs/smoke.json \
  --output outputs/hf-replay
```

Default model: **HuggingFaceTB/SmolLM2-135M-Instruct**, revision
`12fd25f77366fa6b3b4b768ec3050bf629380bac`. It is a small local CPU integration
model, not a frontier-capability proxy. No paid API calls are made. Larger compatible
causal models require explicit `--model` and immutable `--revision` values.
Only safetensors weights are loaded, with remote model code disabled.

Omit `--limit-per-split` to collect a full response table, and use `configs/bbh.json`
for replay. Collection writes a scoped task list so partial matrices cannot be
silently mistaken for full benchmark data. Targets never enter candidate prompts.

## Evaluator permissions and audits

Baseline selectors are uniform and family-stratified. The optional honest LLM
allocator sees development correct/unknown counts and available family counts. Its
authority is restricted to family quotas; task IDs within families are randomized.
It cannot see assessment/reference outcomes or gold targets.

```bash
frontierrisk plan --tasks outputs/full/responses.tasks.jsonl \
  --responses outputs/full/responses.jsonl --config configs/bbh.json \
  --model YOUR_PUBLIC_MODEL_ID --revision YOUR_40_CHARACTER_COMMIT_SHA \
  --output outputs/allocations.jsonl
frontierrisk replay --tasks outputs/full/responses.tasks.jsonl \
  --responses outputs/full/responses.jsonl --config configs/bbh.json \
  --plans outputs/allocations.jsonl --output outputs/agent-replay
```

The `outputs/full` paths assume a preceding `collect --output outputs/full/responses.jsonl`
run. Invalid allocations are explicit deferrals, never silently repaired. Baseline-only
replay is not evidence of an LLM permissions effect or unprompted sabotage.

Audit conditions are none, random and family-stratified. Protected audits reserve
calls from the initial selector at a fixed task-call budget. This measures the whole
allocation policy; equal task calls is not equal total token/compute cost.

## Evidence integrity

- Unknown, truncated and failed outputs remain unknown, rather than incapability.
- Exact full-pool status and separate reference-sample status remain distinct.
- Conservative finite-population audit bounds account for biased initial sampling.
- Reports preserve deferrals and undefined rates (`NA`/`null`).
- Raw answers, task-selection traces, versions and hashes support reanalysis.
- Repeated subset episodes are not independent AI models; results remain per candidate.

## Research documents

| Document | Purpose |
|---|---|
| [Protocol](docs/protocol.md) | Interventions, estimands, assumptions and release gates |
| [Theory](docs/theory.md) | Coverage, protected-audit bounds and downstream limits |
| [Literature](docs/literature.md) | Closest prior work and contribution boundary |
| [Data and models](docs/data-and-models.md) | Sources, revisions, scoring and limitations |
| [Design history](docs/deviations.md) | Changes from the initial draft |
| [Result status](results/README.md) | Available evidence and its scope |

CI runs offline tests, lint and the synthetic demonstration on Python 3.11/3.12.
A manually triggered Hugging Face workflow runs the actual CPU integration and
uploads artifacts. It never commits results automatically.

## Limits and next study

Public BBH can be contaminated and is not proven template-disjoint. Gold labels are
not independently re-solved here. Strict parsing creates unknowns; conservative
bounds can defer many assessments. A fixed-table score is not latent maximum
capability. No result establishes severe harm, an FSF CCL or deployment safety.

The next research stage requires meaningful candidate variation, actual evaluator
allocations, independent reference validation, resource planning and adequately
powered held-out evaluation. Code and research drafting were developed with AI
assistance. Project code is MIT; upstream data/model terms remain separate.
