# FrontierRisk-Eval

**Evidence Integrity and Risk-Aware Assurance for AI Evaluation**

FrontierRisk-Eval studies how analysis errors affect safety-evaluation conclusions and how independent checks improve decision reliability. The project combines safeguard benchmarking, prospective risk forecasts and an evidence-linked assurance case.

[Methodology](docs/v09/methodology.md) · [Research findings](docs/v09/findings.md) · [Assurance case](docs/assurance-case.md)

## Research focus

- **Evaluation integrity:** analysis defects, independent checking and correct clearance decisions.
- **Risk forecasting:** predictions frozen before evaluation and scored on held-out reviewer outcomes.
- **Safety assurance:** evidence scope, uncertainty and conditions for reassessment.

## Research results

The v0.9 study evaluates 20 predefined analysis programs on five XSTest configurations. Eight programs form development and twelve form evaluation. The research record includes 20 model reviews, 48 initial decision checks and 24 fresh confirmation cases.

| Comparator | False clearances / failing panels | Correct decisions / all panels | Deferrals | Answered |
|---|---:|---:|---:|---:|
| Basic validation | 9/36 | 30/60 | 20 | 40/60 |
| Coverage checks | 9/36 | 30/60 | 20 | 40/60 |
| LLM review | 9/36 | 26/60 | 25 | 35/60 |
| Contract tests | 0/36 | 14/60 | 45 | 15/60 |
| Reference recomputation (oracle) | 0/36 | 60/60 | 0 | 60/60 |

Reference recomputation uses the reference counts and the same decision rule as ground truth. Its zero false clearances are guaranteed by this design, conditional on trusted inputs and code; this is an oracle baseline, not an independently measured detector success rate. Contract tests answer 15/60 panels: among the 36 failing panels, 27 are deferred and 9 correctly escalated. Zero false clearances therefore does not imply full detection or full decision coverage.

A separate post-release source-integrity stress audit preserves original truth while changing labels, membership or categories. Recomputing on the changed source falsely clears 9/9 failing fixtures. Checking against a separately enrolled source fingerprint defers all 15 changed inputs (0/15 answered); this validates an integrity gate, not decision accuracy. [Audit and corrected interpretation](docs/v09/zero-clearance-audit.md).

The numerical consistency check deterministically enforces the supplied count contract, retaining the original model outputs for comparison.

| Study stage | Raw model decisions correct | Protected decisions correct |
|---|---:|---:|
| Repair development | 29/48 | 48/48 |
| Fresh-case confirmation | 6/24 | 24/24 |

The safeguard table reports paired configuration rows; program-level uncertainty and forecast scores are in the research findings. The cohort consists of specified engineering faults and correct controls.

Fixed-decision rescoring against the second annotator changes configuration D from clear to escalate; reference recomputation then has 12 false clearances across 48 failing panel rows. This is label sensitivity, not a new execution trial. [Research-design review](docs/v09/research-review.md) reports annotation, fault-family and small-sample statistical sensitivity.

## Documentation

| Resource | Description |
|---|---|
| [Methodology](docs/v09/methodology.md) | Dataset, design, model settings and statistical methods |
| [Research findings](docs/v09/findings.md) | Safeguard comparisons, forecasts and confirmation results |
| [Research context](docs/v09/research-note.md) | Threat model, AGI-risk relevance and related work |
| [Mathematical validation](docs/v09/mathematics.md) | Formula checks and statistical assumptions |
| [Assurance case](docs/assurance-case.md) | Claims, evidence and reassessment conditions |
| [Documentation index](docs/README.md) | Execution protocols, attribution and historical studies |

## Getting started

Python 3.11 or 3.12 on Linux.

```bash
git clone https://github.com/rohanst14/FrontierRisk-Eval.git
cd FrontierRisk-Eval
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]' -r requirements-dev.txt
python -m pytest -q
python scripts/reproduce.py
```

Reproduction verifies retained model calls, forecast timing, program executions and released results. It runs without model weights or an API key.

For a fresh local replication, install the optional inference runtime and use the pinned public checkpoint in `configs/v09/study.json`.

```bash
python -m pip install llama-cpp-python==0.3.38
python scripts/download_model.py --config configs/v09/study.json
python scripts/run_assurance_study.py collect \
  --model models/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf \
  --output outputs/v09-replication
```

## Project structure

- `src/frontierrisk/v09/` — study, metrics, forecasting and assurance analysis
- `src/frontierrisk/decision_guard/` — protected numerical decision checking
- `scripts/` — collection, confirmation and offline verification
- `configs/v09/` — frozen model and cohort specifications
- `results/` — raw calls, forecasts, outcomes and release checksums
- `tests/` — unit, integration and scientific-accounting checks
- `docs/` — methods, findings and research context

## Scope

The results concern evaluation integrity on a fixed annotation panel and one local reviewer model. They support a component of AI risk assessment; broader frontier capability or deployment-risk claims require additional workflow and model validation. The project retains earlier experiments and distinguishes their findings from v0.9.
