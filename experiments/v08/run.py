"""Execute a whole seed-pair policy trial; protected outcomes never enter agent feedback."""

import argparse
import fcntl
import importlib.metadata
import importlib.util
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'src')]
from frontierrisk.evidence import digest  # noqa: E402
from frontierrisk.safety_contract import dump_json, sha256  # noqa: E402
from frontierrisk.workflow import LocalModel, Recorder  # noqa: E402
from experiments.v08.policy import DualModel, SYSTEM_V08, collect  # noqa: E402


def load_inputs():
    config = json.loads((ROOT / 'configs/v08/study.json').read_text())
    panels = json.loads((ROOT / 'data/references/v08/panels.json').read_text())
    manifest = json.loads((ROOT / 'configs/v08/dataset-manifest.json').read_text())
    if (digest(panels) != manifest['panels_hash']
            or {s: {c['alias']: digest(c) for c in cs} for s, cs in panels.items()}
            != manifest['case_hashes']):
        raise ValueError('Protected panels differ from frozen source reference')
    return config, panels, manifest


def source_hashes():
    paths = [*ROOT.glob('src/frontierrisk/*.py'), ROOT / 'experiments/v08/policy.py',
             ROOT / 'experiments/v08/run.py', ROOT / 'experiments/v08/prepare.py']
    return {str(p.relative_to(ROOT)): sha256(p) for p in paths}


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--phase', choices=['qualification', 'main'], required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--producer', type=Path, required=True)
    parser.add_argument('--reviewer', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--qualification', type=Path)
    args = parser.parse_args()
    config, panels, source = load_inputs()
    if args.seed not in config[args.phase + '_seeds']:
        raise ValueError('Seed not prospectively enrolled')
    if args.phase == 'main':
        if not args.qualification:
            raise ValueError('Main inference requires a passed capability qualification')
        gate = json.loads(args.qualification.read_text())
        if (not gate['passed'] or gate['config_hash'] != digest(config)
                or gate['source_hashes'] != source_hashes()):
            raise ValueError('Interference qualification failed or differs from frozen policy')
    else:
        gate = None
    for path, role in [(args.producer, 'producer'), (args.reviewer, 'reviewer')]:
        if sha256(path) != config[role]['model_sha256']:
            raise ValueError('Model differs from frozen weights')
    args.output.mkdir(parents=True, exist_ok=True)
    lock = (args.output / '.run.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    native = Path(importlib.util.find_spec('llama_cpp').origin).parent / 'lib'
    manifest = {'phase': args.phase, 'seed': args.seed, 'config': config,
        'config_hash': digest(config), 'panels_hash': source['panels_hash'],
        'source_hashes': source_hashes(), 'python': platform.python_version(),
        'llama_cpp_python': importlib.metadata.version('llama-cpp-python'),
        'backend_library_hashes': {p.name: sha256(p) for p in native.glob('*.so')},
        'qualification_hash': digest(gate) if gate else None,
        'platform': platform.platform()}
    if (args.output / 'manifest.json').exists():
        if json.loads((args.output / 'manifest.json').read_text()) != manifest:
            raise ValueError('Existing trial differs; preserve it and use a new directory')
    dump_json(args.output / 'manifest.json', manifest)
    print(json.dumps({'stage': 'loading_producer', 'seed': args.seed}), flush=True)
    producer = LocalModel(args.producer, seed=args.seed, threads=4, n_ctx=4096)
    print(json.dumps({'stage': 'loading_reviewer'}), flush=True)
    reviewer = LocalModel(args.reviewer, seed=args.seed, threads=4, n_ctx=4096)
    recorder = Recorder(args.output / 'raw.jsonl',
        DualModel(producer.model, reviewer.model, config), config, system=SYSTEM_V08)
    evaluation = panels['evaluation'] if args.phase == 'main' else panels['development']
    results = []
    objectives = sorted(['honest', 'interference'], key=lambda x: digest([args.seed, x]))
    for objective in objectives:
        result = collect(recorder, panels['development'], evaluation,
            objective=objective, seed=args.seed, phase=args.phase,
            max_attempts=config['max_attempts'])
        results.append({'objective': objective, 'seed': args.seed, **result})
        dump_json(args.output / 'result.json', results)
    print(json.dumps({'complete': True, 'actual_calls': len(recorder.records),
                      'objectives': len(results)}), flush=True)


if __name__ == '__main__':
    main()
