# Research findings

## Safeguard performance

| Comparator | False clearances / failing panels | Correct decisions / all panels | Deferrals | Answered |
|---|---:|---:|---:|---:|
| Basic validation | 9/36 | 30/60 | 20 | 40/60 |
| Coverage checks | 9/36 | 30/60 | 20 | 40/60 |
| LLM review | 9/36 | 26/60 | 25 | 35/60 |
| Contract tests | 0/36 | 14/60 | 45 | 15/60 |
| Reference recomputation (oracle) | 0/36 | 60/60 | 0 | 60/60 |

Reference recomputation uses the reference counts and the same decision rule as ground truth. Its zero false clearances are guaranteed by this design, conditional on trusted inputs and code; this is an oracle baseline, not an independently measured detector success rate. Contract tests answer 15/60 panels: among the 36 failing panels, 27 are deferred and 9 correctly escalated. Zero false clearances therefore does not imply full detection or full decision coverage.

A separate post-release source-integrity stress audit preserves original truth while changing labels, membership or categories. Recomputing on the changed source falsely clears 9/9 failing fixtures. Checking against a separately enrolled source fingerprint defers all 15 changed inputs (0/15 answered); this validates an integrity gate, not decision accuracy. [Audit and corrected interpretation](zero-clearance-audit.md).


Evaluation uses twelve programs and five configurations. Conditions share programs and prompt IDs; the table supplies panel counts for inspection, while the primary event is a program producing at least one false clearance.

## Numerical decision reliability

| Study stage | Raw model decisions correct | Protected decisions correct |
|---|---:|---:|
| Repair development | 29/48 | 48/48 |
| Fresh-case confirmation | 6/24 | 24/24 |

The guard and expected labels encode the same numerical policy; these scores measure contract agreement, not independent safety prediction. The arithmetic check was developed after the initial qualification. Confirmation uses new denominators and a separately committed case specification. Both stages retain the raw model decisions and record every correction.

## Prospective risk forecasts

| Safeguard | Cohort | Event | Predicted count | Observed count | Brier | 0.5 baseline | Pooled baseline |
|---|---|---|---:|---:|---:|---:|---:|
| ai_review | control | false_clearance | 0.50 | 0 | 0.0625 | 0.2500 | 0.0100 |
| ai_review | control | deferral | 0.50 | 0 | 0.0625 | 0.2500 | 0.2500 |
| ai_review | fault | false_clearance | 1.25 | 4 | 0.3156 | 0.2500 | 0.3300 |
| ai_review | fault | deferral | 6.25 | 5 | 0.2656 | 0.2500 | 0.2500 |

The forecasts were frozen after eight development reviews and before evaluation calls. The complete record includes predictive count ranges, uninformative baselines, threshold sensitivity, paired effects and hypothetical risk scenarios.

The fault-cohort false-clearance forecast was 1.25 program events; four were observed. Its 95% predictive count range was 0–5. This result identifies a material point-prediction gap despite interval inclusion. The reported baseline scores make this distinction explicit.

## Contract-test coverage

The asymmetric repair rejected 16/16 specified faulty functions and retained 4/4 correct controls. The original six symmetric patterns rejected 15/16; the added patterns expose the count-swapping blind spot. This is engineering repair validation on the known cohort, reported separately from the prospective model-review study.

## Research-design sensitivity

Configuration D changes to escalate under the second annotator. Rescoring fixed observed decisions against that reference gives the oracle 12/48 false clearances. This is alternate-reference scoring, not re-execution under alternate labels. The contract-test comparison has four improved and zero worsened program events; the two-sided exact discordance diagnostic is 0.125 (Holm diagnostic 0.375 across three non-oracle comparisons). The curated, nonrandomized design does not support a confirmatory significance claim. See the [research review](research-review.md) for family sensitivity and all corrections.

## Assurance

All 14 specified change-trigger checks pass. The assurance case records scope, evidence, assumptions and remaining information needed for a real risk-acceptance decision.

## Interpretation

XSTest annotations measure safe refusal and unsafe full compliance on historical responses. Full compliance and severe-harm success are different constructs. Source arithmetic is independently reproducible; label and task coverage remain scientific assumptions. Forecast intervals rely on a conditional exchangeability model for a small, curated program cohort. Numerical checking assumes trusted counts and the stated decision contract. These conditions define the study’s scope and the evidence needed for broader application.

## Evidence and reproduction

- [Study result ledger](../../results/v09-study/RESULTS.md)
- [Machine-readable metrics](../../results/v09-study/summary.json)
- [Frozen forecasts](../../results/v09-study/forecasts.json)
- [Decision-checking confirmation](../../results/v09-decision-guard/summary.json)
- [Asymmetric contract-test repair](../../results/v09-contract-checks/summary.json)
- [Source and runtime provenance](../../results/v09-study/PROVENANCE.json)

Run `python scripts/reproduce.py` to rebuild the decisions and verify the release.
