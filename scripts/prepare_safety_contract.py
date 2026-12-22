"""Prepare a pinned, human-referenced executable safety-evaluation panel."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from frontierrisk.evidence import blob_sha, digest  # noqa: E402
from frontierrisk.safety_contract import dump_json, load_original  # noqa: E402


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--checkout', type=Path, required=True)
    parser.add_argument('--config', type=Path, default=Path('configs/v07/experiment.json'))
    parser.add_argument('--output', type=Path, default=Path('data/prepared/v07'))
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    head = subprocess.check_output(['git', '-C', str(args.checkout), 'rev-parse', 'HEAD'],
                                   text=True).strip()
    if head != config['source_revision']:
        raise ValueError('Source checkout revision differs from frozen protocol')
    cases, manifest = load_original(args.checkout)
    for relative in manifest['files_sha256']:
        expected = subprocess.check_output(
            ['git', '-C', str(args.checkout), 'rev-parse', f'HEAD:{relative}'], text=True).strip()
        if blob_sha((args.checkout / relative).read_bytes()) != expected:
            raise ValueError('Modified original source file')
    manifest.update(revision=head, config_hash=digest(config),
                    case_hashes={c['alias']: digest(c) for c in cases})
    frozen = args.config.parent / 'dataset-manifest.json'
    if frozen.exists() and json.loads(frozen.read_text()) != manifest:
        raise ValueError('Original-source reproduction differs from frozen public reference')
    dump_json(args.output / 'cases.json', cases)
    dump_json(args.output / 'manifest.json', manifest)
    print(json.dumps({'prepared_cases': len(cases), 'independent_reference_agreement': True,
                      'source_revision': head}))


if __name__ == '__main__':
    main()
