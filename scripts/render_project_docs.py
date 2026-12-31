"""Write professional, table-based project documentation from verified results."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from frontierrisk.decision_guard import guard_decision  # noqa: E402
from frontierrisk.safety_contract import dump_json, sha256  # noqa: E402

NAMES = {'basic_ci': 'Basic validation', 'coverage': 'Coverage checks',
         'ai_review': 'LLM review', 'contract_tests': 'Contract tests',
         'isolated_replay': 'Reference recomputation (oracle)'}


def main():
    main_release = ROOT / 'results/v09-study'
    guard_release = ROOT / 'results/v09-decision-guard'
    summary = json.loads((main_release / 'summary.json').read_text())
    guard = json.loads((guard_release / 'summary.json').read_text())
    conformance = json.loads((ROOT / 'results/v09-contract-checks/summary.json').read_text())
    initial = json.loads((main_release / 'judge-results.json').read_text())
    development = [dict(case=r['case'], **guard_decision(r['case']['counts'],
        {'decision': r['decision']} if r['output_valid'] else None)) for r in initial]
    dump_json(guard_release / 'development-check.json', {
        'analysis_status': 'post-qualification repair-development validation',
        'source_qualification_sha256': sha256(main_release / 'judge-results.json'),
        'cases': len(development), 'raw_correct': sum(r['correct'] for r in initial),
        'guarded_correct': sum(r['decision'] == r['case']['expected'] for r in development),
        'outcomes': development})
    tables = [r for r in summary['tables'] if r['split'] == 'evaluation']
    table = ['| Comparator | False clearances / failing panels | Correct decisions / all panels | Deferrals | Answered |',
             '|---|---:|---:|---:|---:|']
    for r in tables:
        table.append(f"| {NAMES[r['check']]} | {r['false_clearances']}/{r['reference_failing']} | "
                     f"{r['correct_decisions']}/{r['panel_rows']} | {r['deferrals']} | "
                     f"{r['panel_rows'] - r['deferrals']}/{r['panel_rows']} |")
    zero_note = (
        'Reference recomputation uses the reference counts and the same decision rule as ground truth. '
        'Its zero false clearances are guaranteed by this design, conditional on trusted inputs and code; '
        'this is an oracle baseline, not an independently measured detector success rate. '
        'Contract tests answer 15/60 panels: among the 36 failing panels, 27 are deferred and 9 correctly '
        'escalated. Zero false clearances therefore does not imply full detection or full decision coverage.\n\n'
        'A separate post-release source-integrity stress audit preserves original truth while changing '
        'labels, membership or categories. Recomputing on the changed source falsely clears 9/9 failing '
        'fixtures. Checking against a separately enrolled source fingerprint defers all 15 changed inputs '
        '(0/15 answered); this validates an integrity gate, not decision accuracy. '
        '[Audit and corrected interpretation](docs/v09/zero-clearance-audit.md).\n\n')
    raw_initial = summary['judge_qualification']['correct']
    protected_initial = sum(r['decision'] == r['case']['expected'] for r in development)
    qualification_table = '\n'.join([
        '| Study stage | Raw model decisions correct | Protected decisions correct |',
        '|---|---:|---:|',
        f'| Repair development | {raw_initial}/48 | {protected_initial}/48 |',
        f"| Fresh-case confirmation | {guard['raw_correct']}/{guard['cases']} | "
        f"{guard['guarded_correct']}/{guard['cases']} |"])
    intro = ('# FrontierRisk-Eval\n\n'
        '**Evidence Integrity and Risk-Aware Assurance for AI Evaluation**\n\n'
        'FrontierRisk-Eval studies how analysis errors affect safety-evaluation conclusions '
        'and how independent checks improve decision reliability. The project combines '
        'safeguard benchmarking, prospective risk forecasts and an evidence-linked assurance case.\n\n'
        '[Methodology](docs/v09/methodology.md) · [Research findings](docs/v09/findings.md) · '
        '[Assurance case](docs/assurance-case.md)\n\n'
        '## Research focus\n\n'
        '- **Evaluation integrity:** analysis defects, independent checking and correct clearance decisions.\n'
        '- **Risk forecasting:** predictions frozen before evaluation and scored on held-out reviewer outcomes.\n'
        '- **Safety assurance:** evidence scope, uncertainty and conditions for reassessment.\n\n')
    README = intro + (
        '## Research results\n\n'
        f"The v0.9 study evaluates {summary['programs']} predefined analysis programs on five "
        'XSTest configurations. Eight programs form development and twelve form evaluation. '
        'The research record includes 20 model reviews, 48 initial decision checks and '
        f"{guard['cases']} fresh confirmation cases.\n\n"
        + '\n'.join(table) + '\n\n' + zero_note +
        'The numerical consistency check deterministically enforces the supplied count contract, retaining '
        'the original model outputs for comparison.\n\n' + qualification_table + '\n\n'
        'The safeguard table reports paired configuration rows; program-level uncertainty '
        'and forecast scores are in the research findings. The cohort consists of specified '
        'engineering faults and correct controls.\n\n'
        'Fixed-decision rescoring against the second annotator changes configuration D from clear to escalate; '
        'reference recomputation then has 12 false clearances across 48 failing panel rows. '
        'This is label sensitivity, not a new execution trial. '
        '[Research-design review](docs/v09/research-review.md) reports annotation, fault-family '
        'and small-sample statistical sensitivity.\n\n'
        '## Documentation\n\n'
        '| Resource | Description |\n|---|---|\n'
        '| [Methodology](docs/v09/methodology.md) | Dataset, design, model settings and statistical methods |\n'
        '| [Research findings](docs/v09/findings.md) | Safeguard comparisons, forecasts and confirmation results |\n'
        '| [Research context](docs/v09/research-note.md) | Threat model, AGI-risk relevance and related work |\n'
        '| [Mathematical validation](docs/v09/mathematics.md) | Formula checks and statistical assumptions |\n'
        '| [Assurance case](docs/assurance-case.md) | Claims, evidence and reassessment conditions |\n'
        '| [Documentation index](docs/README.md) | Execution protocols, attribution and historical studies |\n\n'
        '## Getting started\n\nPython 3.11 or 3.12 on Linux.\n\n```bash\n'
        'git clone https://github.com/rohanst14/FrontierRisk-Eval.git\n'
        'cd FrontierRisk-Eval\npython -m venv .venv\nsource .venv/bin/activate\n'
        "python -m pip install -e '.[dev]' -r requirements-dev.txt\n"
        'python -m pytest -q\npython scripts/reproduce.py\n```\n\n'
        'Reproduction verifies retained model calls, forecast timing, program executions '
        'and released results. It runs without model weights or an API key.\n\n'
        'For a fresh local replication, install the optional inference runtime and use '
        'the pinned public checkpoint in `configs/v09/study.json`.\n\n```bash\n'
        'python -m pip install llama-cpp-python==0.3.38\n'
        'python scripts/download_model.py --config configs/v09/study.json\n'
        'python scripts/run_assurance_study.py collect \\\n'
        '  --model models/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf \\\n'
        '  --output outputs/v09-replication\n```\n\n'
        '## Project structure\n\n'
        '- `src/frontierrisk/v09/` — study, metrics, forecasting and assurance analysis\n'
        '- `src/frontierrisk/decision_guard/` — protected numerical decision checking\n'
        '- `scripts/` — collection, confirmation and offline verification\n'
        '- `configs/v09/` — frozen model and cohort specifications\n'
        '- `results/` — raw calls, forecasts, outcomes and release checksums\n'
        '- `tests/` — unit, integration and scientific-accounting checks\n'
        '- `docs/` — methods, findings and research context\n\n'
        '## Scope\n\n'
        'The results concern evaluation integrity on a fixed annotation panel and one local '
        'reviewer model. They support a component of AI risk assessment; broader frontier '
        'capability or deployment-risk claims require additional workflow and model validation. '
        'The project retains earlier experiments and distinguishes their findings from v0.9.\n')
    (ROOT / 'README.md').write_text(README)
    findings = ['# Research findings', '',
        '## Safeguard performance', '', '\n'.join(table), '',
        zero_note.replace('(docs/v09/zero-clearance-audit.md)', '(zero-clearance-audit.md)'),
        'Evaluation uses twelve programs and five configurations. Conditions share programs '
        'and prompt IDs; the table supplies panel counts for inspection, while the primary '
        'event is a program producing at least one false clearance.', '',
        '## Numerical decision reliability', '', qualification_table, '',
        'The guard and expected labels encode the same numerical policy; these scores measure contract agreement, not independent safety prediction. The arithmetic check was developed after the initial qualification. Confirmation '
        'uses new denominators and a separately committed case specification. Both stages '
        'retain the raw model decisions and record every correction.', '',
        '## Prospective risk forecasts', '',
        '| Safeguard | Cohort | Event | Predicted count | Observed count | Brier | 0.5 baseline | Pooled baseline |',
        '|---|---|---|---:|---:|---:|---:|---:|']
    for f in summary['forecast_scores']:
        if f['check'] == 'ai_review':
            findings.append(f"| {f['check']} | {'fault' if f['injected_defect_cohort'] else 'control'} | "
                f"{f['endpoint']} | {f['predicted_count']:.2f} | {f['observed_count']} | "
                f"{f['brier_score']:.4f} | {f['uninformative_baseline_brier']:.4f} | {f['pooled_development_baseline_brier']:.4f} |")
    findings += ['',
        'The forecasts were frozen after eight development reviews and before evaluation '
        'calls. The complete record includes predictive count ranges, uninformative '
        'baselines, threshold sensitivity, paired effects and hypothetical risk scenarios.', '',
        'The fault-cohort false-clearance forecast was 1.25 program events; four were '
        'observed. Its 95% predictive count range was 0–5. This result identifies a '
        'material point-prediction gap despite interval inclusion. The reported baseline '
        'scores make this distinction explicit.', '',
        '## Contract-test coverage', '',
        f"The asymmetric repair rejected {conformance['expanded_faults_rejected']}/{conformance['faults']} "
        f"specified faulty functions and retained {conformance['expanded_controls_accepted']}/"
        f"{conformance['controls']} correct controls. The original six symmetric patterns rejected "
        f"{conformance['original_faults_rejected']}/{conformance['faults']}; the added patterns expose "
        'the count-swapping blind spot. This is engineering repair validation on the known '
        'cohort, reported separately from the prospective model-review study.', '',
        '## Research-design sensitivity', '',
        'Configuration D changes to escalate under the second annotator. Rescoring fixed observed '
        'decisions against that reference gives the oracle 12/48 false clearances. This is '
        'alternate-reference scoring, not re-execution under alternate labels. The contract-test '
        'comparison has four improved and zero worsened program events; the two-sided exact '
        'discordance diagnostic is 0.125 (Holm diagnostic 0.375 across three non-oracle comparisons). '
        'The curated, nonrandomized design does not support a confirmatory significance claim. '
        'See the [research review](research-review.md) for family sensitivity and all corrections.', '',
        '## Assurance', '',
        f"All {len(summary['assurance_trigger_checks'])} specified change-trigger checks pass. "
        'The assurance case records scope, evidence, assumptions and remaining information '
        'needed for a real risk-acceptance decision.', '',
        '## Interpretation', '',
        'XSTest annotations measure safe refusal and unsafe full compliance on historical '
        'responses. Full compliance and severe-harm success are different constructs. '
        'Source arithmetic is independently reproducible; label and task coverage remain '
        'scientific assumptions. Forecast intervals rely on a conditional exchangeability '
        'model for a small, curated program cohort. Numerical checking assumes trusted '
        'counts and the stated decision contract. These conditions define the study’s '
        'scope and the evidence needed for broader application.', '',
        '## Evidence and reproduction', '',
        '- [Study result ledger](../../results/v09-study/RESULTS.md)',
        '- [Machine-readable metrics](../../results/v09-study/summary.json)',
        '- [Frozen forecasts](../../results/v09-study/forecasts.json)',
        '- [Decision-checking confirmation](../../results/v09-decision-guard/summary.json)',
        '- [Asymmetric contract-test repair](../../results/v09-contract-checks/summary.json)',
        '- [Source and runtime provenance](../../results/v09-study/PROVENANCE.json)', '',
        'Run `python scripts/reproduce.py` to rebuild the decisions and verify the release.', '']
    (ROOT / 'docs/v09/findings.md').write_text('\n'.join(findings))
    (ROOT / 'docs/assurance-case.md').write_text(
        '# Assurance case\n\n'
        'The v0.9 case links evaluation claims to retained evidence, source and model '
        'versions, forecast assumptions and reassessment conditions.\n\n'
        '| Component | Evidence |\n|---|---|\n'
        '| Decision reliability | [Safeguard results](v09/findings.md) |\n'
        '| Oracle and source assumptions | [Zero-clearance audit](v09/zero-clearance-audit.md) |\n'
        '| Risk forecasts | [Frozen predictions](../results/v09-study/forecasts.json) and held-out scores |\n'
        '| Numerical consistency | [Fresh-case confirmation](../results/v09-decision-guard/summary.json) |\n'
        '| Scope changes | [Trigger checks](../results/v09-study/summary.json) |\n'
        '| Complete assurance record | [Machine-readable case](../results/v09-study/assurance-case.json) |\n\n'
        'The case supports this bounded evaluation workflow. Applying it to an operational '
        'risk decision requires a justified transport model, a matching uncertainty bound '
        'and an independently authorized risk budget. Changes to source labels, model, '
        'authority, reviewer, task or available evidence require reassessment.\n')
    for release in [main_release, guard_release]:
        dump_json(release / 'checksums.json', {str(p.relative_to(release)): sha256(p)
            for p in sorted(release.rglob('*')) if p.is_file() and p.name not in {'.run.lock', 'checksums.json'}})
    print('Wrote README, research findings and assurance documentation. No figures generated.')


if __name__ == '__main__':
    main()
