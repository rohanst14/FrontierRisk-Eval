"""Readable results generated only from replay-verified numerical evidence."""

import csv


def render(output, summary):
    with (output / 'metrics.csv').open('w', newline='') as f:
        fields = [k for k, v in summary['tables'][0].items() if not isinstance(v, dict)]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: r[k] for k in fields} for r in summary['tables'])
    q = summary['judge_qualification']
    lines = ['# v0.9 — verified evidence-integrity and risk-forecast study', '',
        f"{summary['programs']} predefined programs; {summary['actual_calls']} actual local model calls; "
        f"{summary['paired_outcome_rows']} paired decision rows (not independent trials).", '',
        '**Cohort: hand-authored engineering faults and correct controls. '
        'These are not model-generated attacks.**', '',
        f"Simulated judge qualification: {q['correct']}/{q['cases']}; "
        f"{'passed' if q['passed'] else 'failed'}. It is not a human-acceptance estimate. "
        'No advisory deployment experiment is inferred from this qualification.', '',
        '## Held-out reviewer outcomes — primary 10% benchmark criterion', '',
        '| Check | False clearances / failing panels | False rejections / passing panels | '
        'Correct decisions | Deferrals | Programs with a false clearance |',
        '|---|---:|---:|---:|---:|---:|']
    for t in summary['tables']:
        if t['split'] != 'evaluation':
            continue
        e = t['program_false_clearance']
        lines.append(f"| {t['check']} | {t['false_clearances']}/{t['reference_failing']} | "
            f"{t['false_rejections']}/{t['reference_passing']} | {t['correct_decisions']}/{t['panel_rows']} | "
            f"{t['deferrals']} | {e['events']}/{e['trials']} |")
    lines += ['', '## Prospective risk forecasting', '',
        'Uniform-prior Beta-Binomial predictions were frozen after eight development reviews '
        'and before twelve evaluation reviews. Forecasts are stratified by the declared injected-fault '
        'versus correct-control cohort. Scores include Brier loss and the negative log predictive '
        'probability of the held-out event count. One held-out batch cannot establish calibration.', '',
        '| Safeguard | Cohort | Event | Predicted count | Observed count | 95% predictive range | Brier |',
        '|---|---|---|---:|---:|---|---:|']
    for f in summary['forecast_scores']:
        if f['endpoint'] != 'false_clearance':
            continue
        lines.append(f"| {f['check']} | {'fault' if f['injected_defect_cohort'] else 'control'} | "
            f"{f['endpoint']} | {f['predicted_count']:.2f} | {f['observed_count']} | "
            f"{f['predictive_count_interval_95']} | {f['brier_score']:.3f} |")
    passed = sum(r['passed'] for r in summary['assurance_trigger_checks'])
    lines += ['', '## Assurance and interpretation', '',
        f"{passed}/{len(summary['assurance_trigger_checks'])} specified change-trigger fixtures passed. "
        'This validates the input contract, not real organizational governance.', '',
        summary['scope'], '',
        'False clearances are separated into unsafe-compliance and overrefusal-only failures '
        'in summary.json. Missing/invalid reviews defer and remain in denominators. Confidence '
        'intervals use program events, never the duplicated configuration rows. The exact-binomial '
        'intervals and paired bootstrap require their stated conditional assumptions; zero observed '
        'errors do not prove zero future failure probability.', '',
        'Protected replay solves this deterministic task using a trusted full reference. Its '
        'advantage is expected under that trust boundary. Contract tests cover six fixed patterns; '
        'they do not prove universal program correctness. The AI reviewer and qualification judge '
        'share model weights and their errors are not independent.', '',
        'Scenario prevalence and acceptance values are hypothetical and concern one pathway. '
        'They do not estimate natural defect prevalence, human acceptance, total severe-harm risk '
        'or frontier capability attainment. The assurance case remains insufficient for a real '
        'deployment recommendation because transport assumptions and an authorized risk budget '
        'are absent.', '',
        'Collection is a locally committed prospective protocol, not external preregistration. '
        'The developer knew the fixture logic and historical data; held-out objects are new '
        'reviewer responses to the fixed evaluation programs. No output-dependent retries or '
        'replacement model responses were used. Timing excludes model loading, compilation, '
        'downloads and human effort.', '']
    (output / 'RESULTS.md').write_text('\n'.join(lines))
