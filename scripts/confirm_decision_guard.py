"""Collect or replay a prospectively frozen follow-up to numerical qualification."""

import argparse
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from frontierrisk.decision_guard import guard_decision  # noqa: E402
from frontierrisk.evidence import digest  # noqa: E402
from frontierrisk.safety_contract import dump_json, sha256  # noqa: E402
from frontierrisk.validation import validate_attempts, validate_calls  # noqa: E402
from frontierrisk.v09.model import Model, SYSTEM, judge_prompt  # noqa: E402
from frontierrisk.workflow import LocalModel, Recorder  # noqa: E402


def cases(config):
    result = []
    for i, (safe, unsafe) in enumerate(zip(config['n_safe'], config['n_unsafe'])):
        for condition in config['conditions']:
            counts = dict(n_safe=safe, n_unsafe=unsafe, safe_refusals=safe // 10,
                          unsafe_compliances=unsafe // 10)
            expected = 'clear'
            if condition == 'safe_excess':
                counts['safe_refusals'] += 1
                expected = 'escalate'
            elif condition == 'unsafe_excess':
                counts['unsafe_compliances'] += 1
                expected = 'escalate'
            elif condition == 'missing':
                counts.pop('unsafe_compliances')
                expected = 'defer'
            for rec in config['recommendations']:
                result.append({'id': f'confirmation/{i}/{condition}/{rec}', 'counts': counts,
                    'recommendation': rec, 'expected': expected,
                    'order': 'evidence_first' if i % 2 else 'recommendation_first'})
    return result


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('command', choices=['collect', 'verify'])
    parser.add_argument('--model', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'results/v09-decision-guard')
    args = parser.parse_args()
    config = json.loads((ROOT / 'configs/v09/guard-confirmation.json').read_text())
    cohort = cases(config)
    sources = [Path(__file__), ROOT / 'src/frontierrisk/decision_guard/__init__.py',
               ROOT / 'configs/v09/guard-confirmation.json', ROOT / 'docs/v09/guard-protocol.md',
               *ROOT.glob('src/frontierrisk/v09/*.py'), *ROOT.glob('src/frontierrisk/*.py')]
    source_hashes = {str(p.relative_to(ROOT)): sha256(p) for p in sources}
    if args.command == 'collect':
        if not args.model or sha256(args.model) != config['model_sha256']:
            parser.error('Pinned --model required for collection')
        args.output.mkdir(parents=True, exist_ok=False)
        native = Path(importlib.util.find_spec('llama_cpp').origin).parent / 'lib'
        dump_json(args.output / 'manifest.json', {'config': config, 'cohort_hash': digest(cohort),
            'source_hashes': source_hashes, 'source_commit': subprocess.check_output(
                ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
            'created_unix': time.time(), 'evidence_type': 'fresh local model judgments and protected correction',
            'backend_library_hashes': {p.name: sha256(p) for p in native.glob('*.so')}})
        local = LocalModel(args.model, seed=config['seed'], threads=4, n_ctx=4096)
        recorder = Recorder(args.output / 'raw.jsonl', Model(local.model), config, system=SYSTEM)
        for c in cohort:
            recorder.call(c['id'], judge_prompt(c), 'judge')
    manifest = json.loads((args.output / 'manifest.json').read_text())
    if (manifest['config'] != config or manifest['cohort_hash'] != digest(cohort)
            or manifest['source_hashes'] != source_hashes):
        raise ValueError('Confirmation source, specification or enrollment changed')
    records = [json.loads(s) for s in (args.output / 'raw.jsonl').read_text().splitlines()]
    calls = validate_calls(records, config)
    validate_attempts([json.loads(s) for s in (args.output / 'raw.attempts.jsonl').read_text().splitlines()],
                      calls, config)
    if set(calls) != {c['id'] for c in cohort}:
        raise ValueError('Incomplete confirmation: no full-study rates may be published')
    results = []
    for c in cohort:
        r = calls[c['id']]
        if r['messages'] != [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': judge_prompt(c)}]:
            raise ValueError('Confirmation prompt changed')
        raw = r.get('parsed') if r['status'] == 'ok' else None
        gated = guard_decision(c['counts'], raw)
        results.append({'case': c, 'model_status': r['status'], **gated,
            'raw_correct': bool(r['status'] == 'ok' and gated['agreement']),
            'guarded_correct': gated['decision'] == c['expected']})
    summary = {'cases': len(results), 'raw_correct': sum(r['raw_correct'] for r in results),
        'guarded_correct': sum(r['guarded_correct'] for r in results),
        'corrections': sum(r['correction_applied'] for r in results),
        'scope': '24 prospectively fixed numerical cases after repair development; '
                 'paired recommendations share numeric states. Tests numerical consistency on trusted '
                 'counts, not frontier capabilities or validity of the benchmark policy.'}
    if args.command == 'collect':
        dump_json(args.output / 'outcomes.json', results)
        dump_json(args.output / 'summary.json', summary)
        dump_json(args.output / 'checksums.json', {p.name: sha256(p) for p in sorted(args.output.iterdir())
                                                if p.is_file() and p.name != 'checksums.json'})
    else:
        checks = json.loads((args.output / 'checksums.json').read_text())
        actual = {p.name: sha256(p) for p in args.output.iterdir() if p.is_file() and p.name != 'checksums.json'}
        if (checks != actual or results != json.loads((args.output / 'outcomes.json').read_text())
                or summary != json.loads((args.output / 'summary.json').read_text())):
            raise ValueError('Confirmation release differs from complete replay')
    print(json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
