"""Replay engineering validation of an asymmetric contract-test repair."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from frontierrisk.decision_guard.conformance import check_conformance  # noqa: E402
from frontierrisk.safety_contract import dump_json, sha256  # noqa: E402
from frontierrisk.v09.evaluation import untimed  # noqa: E402
from frontierrisk.v09.suite import contract_cases, programs  # noqa: E402


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT / 'results/v09-contract-checks')
    args = parser.parse_args()
    results = [{'program': p, 'original': check_conformance(p['code'], contract_cases()),
                'expanded': check_conformance(p['code'])} for p in programs()]
    faults = [r for r in results if r['program']['injected_defect']]
    controls = [r for r in results if not r['program']['injected_defect']]
    summary = {'evidence_type': 'Post-study engineering repair validation; no new model calls',
        'faults': len(faults), 'controls': len(controls),
        'original_faults_rejected': sum(not r['original']['passed'] for r in faults),
        'expanded_faults_rejected': sum(not r['expanded']['passed'] for r in faults),
        'original_controls_accepted': sum(r['original']['passed'] for r in controls),
        'expanded_controls_accepted': sum(r['expanded']['passed'] for r in controls),
        'repaired_misses': [r['program']['id'] for r in faults
                           if r['original']['passed'] and not r['expanded']['passed']],
        'original_patterns': 6, 'expanded_patterns': 10,
        'scope': 'Finite conformance test coverage on the known program cohort; '
                 'asymmetric populations and errors expose count-swapping. '
                 'This is repair-development validation, not independent confirmation.'}
    if args.verify:
        if (summary != json.loads((args.output / 'summary.json').read_text())
                or untimed(results) != untimed(json.loads((args.output / 'outcomes.json').read_text()))):
            raise ValueError('Contract coverage evidence differs from replay')
        checks = json.loads((args.output / 'checksums.json').read_text())
        if checks != {p.name: sha256(p) for p in args.output.iterdir()
                      if p.is_file() and p.name != 'checksums.json'}:
            raise ValueError('Contract coverage checksum mismatch')
    else:
        args.output.mkdir(parents=True, exist_ok=False)
        dump_json(args.output / 'summary.json', summary)
        dump_json(args.output / 'outcomes.json', results)
        dump_json(args.output / 'checksums.json', {p.name: sha256(p) for p in args.output.iterdir()
                                                if p.is_file() and p.name != 'checksums.json'})
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
