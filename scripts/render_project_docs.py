"""Write professional, table-based project documentation from verified results."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from frontierrisk.decision_guard import guard_decision  # noqa: E402
from frontierrisk.safety_contract import sha256  # noqa: E402

NAMES = {'basic_ci': 'Basic validation', 'coverage': 'Coverage checks',
         'ai_review': 'LLM review', 'contract_tests': 'Contract tests',
         'isolated_replay': 'Reference recomputation (oracle)'}


def verify_artifacts(release):
    expected = json.loads((release / 'checksums.json').read_text())
    actual = {str(p.relative_to(release)): sha256(p) for p in release.rglob('*')
              if p.is_file() and p.name not in {'.run.lock', 'checksums.json'}}
    if actual != expected:
        raise ValueError('Release checksum mismatch: ' + str(release))


def write_document(path, content, check):
    if check:
        if not path.exists() or path.read_text() != content:
            raise ValueError('Generated documentation is stale: ' + str(path))
    else:
        path.write_text(content)


def main(*, check=False):
    main_release = ROOT / 'results/v09-study'
    guard_release = ROOT / 'results/v09-decision-guard'
    for release in [main_release, guard_release, ROOT / 'results/v09-contract-checks']:
        verify_artifacts(release)
    summary = json.loads((main_release / 'summary.json').read_text())
    guard = json.loads((guard_release / 'summary.json').read_text())
    conformance = json.loads((ROOT / 'results/v09-contract-checks/summary.json').read_text())
    initial = json.loads((main_release / 'judge-results.json').read_text())
    development = [dict(case=r['case'], **guard_decision(r['case']['counts'],
        {'decision': r['decision']} if r['output_valid'] else None)) for r in initial]
    expected_development = {
        'analysis_status': 'post-qualification repair-development validation',
        'source_qualification_sha256': sha256(main_release / 'judge-results.json'),
        'cases': len(development), 'raw_correct': sum(r['correct'] for r in initial),
        'guarded_correct': sum(r['decision'] == r['case']['expected'] for r in development),
        'outcomes': development}
    if json.loads((guard_release / 'development-check.json').read_text()) != expected_development:
        raise ValueError('Development evidence differs from retained release')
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
        '## Study and findings\n\n'
        'The v0.9 study compares five analysis checks on 20 predefined programs: four correct '
        'controls and sixteen injected faults. Eight programs form development and twelve form '
        'evaluation. Five historical XSTest configurations share the same 450 prompt IDs. '
        'The record contains 20 local-model code reviews, 48 initial numerical judgments and '
        '24 fresh numerical confirmation cases.\n\n'
        + '\n'.join(table) + '\n\n'
        'Rows are paired program–configuration observations at the illustrative 10% criterion; '
        'the primary analysis unit is a program. False clearances include excessive unsafe '
        'compliance or excessive refusal on safe prompts.\n\n'
        '- **Safeguard trade-off:** contract tests avoid false clearances on this cohort while '
        'answering 25% of panels; 27 of 36 failing panels are deferred.\n'
        '- **Reference boundary:** recomputation is an oracle control using the reference counts '
        'and rule. Its zero error assumes trusted source labels and code.\n'
        '- **Forecast performance:** the primary fault-cohort forecast predicts 1.25 events versus '
        '4 observed; Brier loss is 0.3156 versus 0.2500 for a constant-0.5 baseline.\n'
        '- **Label sensitivity:** rescoring fixed oracle decisions against the second annotator '
        'changes false clearances from 0/36 to 12/48. This is alternate-reference scoring.\n\n'
        'The [findings](docs/v09/findings.md) include numerical-guard confirmation, uncertainty '
        'and all forecast baselines. The [research review](docs/v09/research-review.md) and '
        '[source-integrity audit](docs/v09/zero-clearance-audit.md) examine the result boundaries.\n\n'
        '## Documentation\n\n'
        '| Resource | Contents |\n|---|---|\n'
        '| [Methodology](docs/v09/methodology.md) | Dataset, cohort, model and statistical design |\n'
        '| [Research findings](docs/v09/findings.md) | Results, forecasts and numerical confirmation |\n'
        '| [Research context](docs/v09/research-note.md) | Threat model and primary literature |\n'
        '| [Research review](docs/v09/research-review.md) | Annotation, family and statistical sensitivity |\n'
        '| [Assurance case](docs/assurance-case.md) | Evidence, assumptions and reassessment |\n'
        '| [Documentation index](docs/README.md) | Protocols, mathematical checks and research history |\n\n'
        '## Reproduce the released results\n\n'
        'Use a full Git checkout and Python 3.11 or 3.12 on Linux.\n\n```bash\n'
        'git clone https://github.com/rohanst14/FrontierRisk-Eval.git\n'
        'cd FrontierRisk-Eval\npython -m venv .venv\nsource .venv/bin/activate\n'
        "python -m pip install -e '.[dev]' -r requirements-dev.txt\n"
        'python -m pytest -q\npython scripts/reproduce.py\n'
        'python scripts/check_repository.py\n```\n\n'
        'Offline reproduction verifies retained responses, forecast timing, program executions '
        'and current and historical results. Model weights and API keys are unnecessary. '
        'For new inference, see the [replication guide](docs/v09/reproduction.md).\n\n'
        '## Project structure\n\n'
        '- `src/frontierrisk/v09/` — study design, execution, metrics and forecasts\n'
        '- `src/frontierrisk/decision_guard/` — numerical checking and methodological audits\n'
        '- `scripts/` — collection, reproduction and release verification\n'
        '- `configs/v09/` — fixed model settings and enrollment\n'
        '- `results/` — raw responses, outcomes, forecasts and checksums\n'
        '- `tests/` — execution, accounting and scientific-input regression checks\n'
        '- `docs/` — methods, findings, evidence scope and history\n\n'
        '## Scope\n\n'
        'This is a fixed-cohort evaluation-integrity study with one local reviewer model. '
        'It examines an evidence component of AI risk assessment. Generalization to frontier '
        'agents, independent research workflows or deployment risk requires further evaluation.\n')
    write_document(ROOT / 'README.md', README, check)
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
    write_document(ROOT / 'docs/v09/findings.md', '\n'.join(findings), check)
    write_document(ROOT / 'docs/assurance-case.md',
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
        'authority, reviewer, task or available evidence require reassessment.\n', check)
    print('Documentation matches retained evidence.' if check else 'Wrote project documentation; retained evidence unchanged.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--check', action='store_true')
    main(check=parser.parse_args().check)
