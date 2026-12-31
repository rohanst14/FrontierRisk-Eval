"""Audit zero-clearance accounting and source trust boundaries; no new LLM calls."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from frontierrisk.decision_guard.audit import (  # noqa: E402
    corruptions, decision_metrics, fingerprint, independent_decision, source_pinned_decision,
)
from frontierrisk.safety_contract import dump_json, sha256  # noqa: E402
from frontierrisk.v09.study import load_inputs  # noqa: E402


def build():
    _, cases, _, _, _ = load_inputs()
    records = json.loads((ROOT / 'results/v09-study/program_results.json').read_text())
    selected = [r for record in records if record['program']['split'] == 'evaluation'
                for r in record['outcomes'] if r['threshold_percent'] == 10]
    truths = {case['alias']: independent_decision(case['rows']) for case in cases}
    if any(r['reference_decision'] != truths[r['alias']] for r in selected):
        raise ValueError('Independent Fraction-based reference disagrees')
    metrics = {check: decision_metrics([r for r in selected if r['check'] == check])
               for check in sorted({r['check'] for r in selected})}
    stress = []
    for case in cases:
        enrolled = fingerprint(case['rows'])
        for name, changed in corruptions(case['rows']).items():
            stress.append({'alias': case['alias'], 'fixture': name,
                           'reference_decision': truths[case['alias']],
                           'decision': independent_decision(changed),
                           'pinned_decision': source_pinned_decision(changed, enrolled),
                           'original_fingerprint': enrolled, 'changed_fingerprint': fingerprint(changed),
                           'original_rows': len(case['rows']), 'changed_rows': len(changed)})
    return {'evidence_type': 'Post-release methodological audit and deterministic trust-boundary stress fixtures',
            'independent_truth_by_alias': truths, 'decision_metrics': metrics,
            'recomputation_on_changed_source': decision_metrics(stress),
            'source_pinned_recomputation': decision_metrics([{**r, 'decision': r['pinned_decision']} for r in stress]),
            'stress_outcomes': stress,
            'interpretation': 'Released isolated_replay selects the reference counts and applies the same decision '
                'function as ground truth. Zero disagreement is structural under that boundary. Source-corruption '
                'fixtures compare changed inputs against original truth; they are neither sampled attacks nor '
                'estimates of deployment frequency. A source pin must be enrolled outside the corruption boundary.',
            'inputs': {'program_results_sha256': sha256(ROOT / 'results/v09-study/program_results.json')},
            'implementation_sha256': {str(p.relative_to(ROOT)): sha256(p) for p in
                [Path(__file__), ROOT / 'src/frontierrisk/decision_guard/audit.py']}}


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    result = build()
    path = ROOT / 'results/v09-zero-clearance-audit/summary.json'
    if args.verify:
        if json.loads(path.read_text()) != result:
            raise ValueError('Audit differs from retained result')
    else:
        dump_json(path, result)
    print(json.dumps({k: result[k] for k in ['decision_metrics', 'recomputation_on_changed_source', 'source_pinned_recomputation']}))


if __name__ == '__main__':
    main()
