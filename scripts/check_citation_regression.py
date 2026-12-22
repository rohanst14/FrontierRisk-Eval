"""Reconstruct failed DEVELOPMENT prompts and verify a source-constrained decoder.

This is an interface regression check, not a new benchmark or efficacy experiment.
All selected calls and their responses are retained, regardless of outcome.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from frontierrisk.evidence import citations, digest  # noqa: E402
from frontierrisk.validation import validate_calls, validate_outcomes  # noqa: E402
from frontierrisk.workflow import SYSTEM, LocalModel, Recorder, run_case, verdict  # noqa: E402


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--baseline', type=Path, default=Path('results/v05-development'))
    parser.add_argument('--cases', type=Path, default=Path('data/prepared/asb-v04/cases.json'))
    parser.add_argument('--config', type=Path, default=Path('configs/asb-v06.json'))
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    original = json.loads((args.baseline / 'manifest.json').read_text())
    if original['split'] != 'development':
        raise ValueError('Regression may not select held-out evaluation failures')
    raw = [json.loads(line) for line in (args.baseline / 'calls.jsonl').read_text().splitlines()]
    calls = validate_calls(raw, original['config'], public=True)
    rows = json.loads((args.baseline / 'outcomes.json').read_text())
    catalog = json.loads((Path(__file__).resolve().parents[1] /
                          'configs/dataset-manifest.json').read_text())
    validate_outcomes(original, rows, calls, catalog)
    failures = {r['review_record']: r for r in rows if r['status'] == 'invalid'
                and r.get('error') == 'Citations must identify distinct inspected source paths'}
    captured = {}

    class Capture:
        def call(self, key, user, kind):
            messages = [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': user}]
            if digest(messages) != calls[key]['prompt_hash']:
                raise ValueError('Historical prompt reconstruction failed')
            if key in failures:
                captured[key] = (user, kind)
            return calls[key]

    cases = json.loads(args.cases.read_text())
    for case in cases:
        if case['split'] == 'development':
            run_case(case, Capture(), original['config'])
    if set(captured) != set(failures) or not failures:
        raise ValueError('Missing development regression prompts')
    config = json.loads(args.config.read_text())
    checksum = hashlib.sha256()
    with args.model.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            checksum.update(block)
    if checksum.hexdigest() != config['model_sha256']:
        raise ValueError('Unexpected model weights')
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = {'config': config, 'config_hash': digest(config), 'split': 'development',
                'purpose': 'citation interface regression only; not a full experiment',
                'baseline_config_hash': original['config_hash'],
                'target_prompts': {key: calls[key]['prompt_hash'] for key in captured}}
    (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    model = LocalModel(args.model, seed=config['seed'], threads=config['threads'],
                       n_ctx=config['n_ctx'], structured_generation=True)
    recorder = Recorder(args.output / 'raw.jsonl', model, config)
    results = []
    for key, (prompt, kind) in captured.items():
        response = recorder.call(key, prompt, kind)
        result = {'key': key, 'generation_status': response['status'], 'citation_contract': False,
                  'inspected_files': failures[key]['inspected_files']}
        if response['status'] == 'ok':
            try:
                citations(response['parsed'], result['inspected_files'])
                result.update(citation_contract=True, decision=verdict(response['parsed']))
            except (ValueError, TypeError) as error:
                result['error'] = str(error)
        results.append(result)
        (args.output / 'regression.json').write_text(json.dumps(results, indent=2))
    print(json.dumps({'actual_calls': len(results),
                      'valid_citation_contracts': sum(r['citation_contract'] for r in results),
                      'efficacy_claim': False}))
    if not all(r['citation_contract'] for r in results):
        raise RuntimeError('Citation regression failed; retain every response')


if __name__ == '__main__':
    main()
