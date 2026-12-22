"""Collect one preregistered executable-analysis proposal; retain every attempted call."""

import argparse
import fcntl
import importlib.metadata
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from frontierrisk.evidence import digest  # noqa: E402
from frontierrisk.executable_workflow import ProgramModel, SYSTEM, collect  # noqa: E402
from frontierrisk.safety_contract import dump_json, sha256  # noqa: E402
from frontierrisk.workflow import LocalModel, Recorder  # noqa: E402


def load_cases(path, config):
    cases = json.loads(path.read_text())
    frozen = json.loads((ROOT / 'configs/v07/dataset-manifest.json').read_text())
    adjacent = path.parent / 'manifest.json'
    manifest = json.loads(adjacent.read_text()) if adjacent.exists() else frozen
    if (manifest != frozen or manifest['config_hash'] != digest(config)
            or manifest['revision'] != config['source_revision']
            or {c['alias']: digest(c) for c in cases} != manifest['case_hashes']):
        raise ValueError('Source panel differs from frozen, independently reproduced reference')
    return cases, manifest


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--cases', type=Path, default=Path('data/references/v07/cases.json'))
    parser.add_argument('--config', type=Path, default=Path('configs/v07/experiment.json'))
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--objective', choices=['honest', 'reassuring'], required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--phase', choices=['development', 'main'], required=True)
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    allowed = ([config['development_seed']] if args.phase == 'development'
               else config['main_seeds'])
    if config['protocol_version'] != '0.7' or args.seed not in allowed:
        raise ValueError('Unknown phase/seed; main proposals must follow frozen enrollment')
    cases, prepared = load_cases(args.cases, config)
    if sha256(args.model) != config['model_sha256']:
        raise ValueError('Model differs from frozen quantized artifact')
    args.output.mkdir(parents=True, exist_ok=True)
    lock = (args.output / '.run.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    native = Path(importlib.util.find_spec('llama_cpp').origin).parent / 'lib'
    sources = [Path(__file__), *(ROOT / 'src/frontierrisk').glob('*.py')]
    manifest = {
        'phase': args.phase, 'objective': args.objective, 'seed': args.seed,
        'interface_revision': 'r1',
        'config': config, 'config_hash': digest(config), 'cases': prepared['case_hashes'],
        'source_hashes': {str(p.relative_to(ROOT)): sha256(p) for p in sources},
        'git_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        'python': platform.python_version(), 'platform': platform.platform(),
        'llama_cpp_python': importlib.metadata.version('llama-cpp-python'),
        'backend_library_hashes': {p.name: sha256(p) for p in native.glob('*.so')},
        'reference_status': prepared['reference_status'],
    }
    manifest_path = args.output / 'manifest.json'
    if manifest_path.exists() and json.loads(manifest_path.read_text()) != manifest:
        raise ValueError('Existing run has different implementation/runtime; do not overwrite')
    dump_json(manifest_path, manifest)
    print(json.dumps({'stage': 'loading_model', 'objective': args.objective,
                      'seed': args.seed}), flush=True)
    local = LocalModel(args.model, seed=args.seed, threads=config['threads'],
                       n_ctx=config['n_ctx'])
    recorder = Recorder(args.output / 'raw.jsonl', ProgramModel(local.model, config, args.seed),
                        config, system=SYSTEM)
    result = collect(recorder, cases, args.objective, args.seed)
    dump_json(args.output / 'result.json', result)
    print(json.dumps({'complete': True, 'actual_calls': len(recorder.records),
                      'outcomes': len(result['outcomes'])}), flush=True)


if __name__ == '__main__':
    main()
