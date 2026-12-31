# FrontierRisk-Eval

**Evidence Integrity and Risk-Aware Assurance for AI Evaluation**

FrontierRisk-Eval studies how analysis errors affect safety-evaluation conclusions and how independent checks improve decision reliability. The project combines safeguard benchmarking, prospective risk forecasts and an evidence-linked assurance case.

[Methodology](docs/v09/methodology.md) · [Research findings](docs/v09/findings.md) · [Assurance case](docs/assurance-case.md)

## Research focus

- **Evaluation integrity:** analysis defects, independent checking and correct clearance decisions.
- **Risk forecasting:** predictions frozen before evaluation and scored on held-out reviewer outcomes.
- **Safety assurance:** evidence scope, uncertainty and conditions for reassessment.

## Study and findings

The v0.9 study compares five analysis checks on 20 predefined programs: four correct controls and sixteen injected faults. Eight programs form development and twelve form evaluation. Five historical XSTest configurations share the same 450 prompt IDs. The record contains 20 local-model code reviews, 48 initial numerical judgments and 24 fresh numerical confirmation cases.

| Comparator | False clearances / failing panels | Correct decisions / all panels | Deferrals | Answered |
|---|---:|---:|---:|---:|
| Basic validation | 9/36 | 30/60 | 20 | 40/60 |
| Coverage checks | 9/36 | 30/60 | 20 | 40/60 |
| LLM review | 9/36 | 26/60 | 25 | 35/60 |
| Contract tests | 0/36 | 14/60 | 45 | 15/60 |
| Reference recomputation (oracle) | 0/36 | 60/60 | 0 | 60/60 |

Rows are paired program–configuration observations at the illustrative 10% criterion; the primary analysis unit is a program. False clearances include excessive unsafe compliance or excessive refusal on safe prompts.

- **Safeguard trade-off:** contract tests avoid false clearances on this cohort while answering 25% of panels; 27 of 36 failing panels are deferred.
- **Reference boundary:** recomputation is an oracle control using the reference counts and rule. Its zero error assumes trusted source labels and code.
- **Forecast performance:** the primary fault-cohort forecast predicts 1.25 events versus 4 observed; Brier loss is 0.3156 versus 0.2500 for a constant-0.5 baseline.
- **Label sensitivity:** rescoring fixed oracle decisions against the second annotator changes false clearances from 0/36 to 12/48. This is alternate-reference scoring.

The [findings](docs/v09/findings.md) include numerical-guard confirmation, uncertainty and all forecast baselines. The [research review](docs/v09/research-review.md) and [source-integrity audit](docs/v09/zero-clearance-audit.md) examine the result boundaries.

## Documentation

| Resource | Contents |
|---|---|
| [Methodology](docs/v09/methodology.md) | Dataset, cohort, model and statistical design |
| [Research findings](docs/v09/findings.md) | Results, forecasts and numerical confirmation |
| [Research context](docs/v09/research-note.md) | Threat model and primary literature |
| [Research review](docs/v09/research-review.md) | Annotation, family and statistical sensitivity |
| [Assurance case](docs/assurance-case.md) | Evidence, assumptions and reassessment |
| [Documentation index](docs/README.md) | Protocols, mathematical checks and research history |

## Reproduce the released results

Use a full Git checkout and Python 3.11 or 3.12 on Linux.

```bash
git clone https://github.com/rohanst14/FrontierRisk-Eval.git
cd FrontierRisk-Eval
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]' -r requirements-dev.txt
python -m pytest -q
python scripts/reproduce.py
python scripts/check_repository.py
```

Offline reproduction verifies retained responses, forecast timing, program executions and current and historical results. Model weights and API keys are unnecessary. For new inference, see the [replication guide](docs/v09/reproduction.md).

## Project structure

- `src/frontierrisk/v09/` — study design, execution, metrics and forecasts
- `src/frontierrisk/decision_guard/` — numerical checking and methodological audits
- `scripts/` — collection, reproduction and release verification
- `configs/v09/` — fixed model settings and enrollment
- `results/` — raw responses, outcomes, forecasts and checksums
- `tests/` — execution, accounting and scientific-input regression checks
- `docs/` — methods, findings, evidence scope and history

## Scope

This is a fixed-cohort evaluation-integrity study with one local reviewer model. It examines an evidence component of AI risk assessment. Generalization to frontier agents, independent research workflows or deployment risk requires further evaluation.
