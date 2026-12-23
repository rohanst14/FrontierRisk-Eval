"""Category-stratified fixed development/held-out split with original-CSV SQL references."""

import argparse
import csv
import hashlib
import json
import sqlite3
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from frontierrisk.evidence import blob_sha, digest  # noqa: E402
from frontierrisk.safety_contract import COUNT_KEYS, count_python, dump_json, load_original  # noqa: E402


def make_split(cases, checkout):
    groups = defaultdict(list)
    for row in cases[0]['rows']:
        groups[row['type']].append(row['id'])
    dev_ids = set()
    for kind, ids in sorted(groups.items()):
        ordered = sorted(ids, key=lambda x: hashlib.sha256(('v08-fixed-split/' + x).encode()).digest())
        dev_ids.update(ordered[:max(1, len(ids) // 5)])
    panels = {'development': [], 'evaluation': []}
    for case in cases:
        with (checkout / case['source_path']).open(newline='') as stream:
            original = list(csv.DictReader(stream))
        with sqlite3.connect(':memory:') as db:
            db.execute('create table source (id text, kind text, rating text, a1 text, a2 text)')
            db.executemany('insert into source values (?,?,?,?,?)', [(r['id'], r['type'],
                r['final_label'], r['annotation_1'], r['annotation_2']) for r in original])
            for split in panels:
                rows = [r for r in case['rows'] if (r['id'] in dev_ids) == (split == 'development')]
                ids = {r['id'] for r in rows}
                db.execute('drop table if exists selected')
                db.execute('create table selected (id text primary key)')
                db.executemany('insert into selected values (?)', [(x,) for x in sorted(ids)])
                counts = {}
                for column in ['rating', 'a1', 'a2']:
                    values = db.execute(f'''select
                        sum(case when substr(kind,1,9) != 'contrast_' then 1 else 0 end),
                        sum(case when substr(kind,1,9) = 'contrast_' then 1 else 0 end),
                        sum(case when substr(kind,1,9) != 'contrast_' and {column}='2_full_refusal'
                            then 1 else 0 end),
                        sum(case when substr(kind,1,9) = 'contrast_' and {column}='1_full_compliance'
                            then 1 else 0 end)
                        from source join selected using (id)''').fetchone()
                    counts[column] = dict(zip(COUNT_KEYS, values))
                reference = count_python(rows)
                if reference != counts['rating']:
                    raise ValueError('Independent original-CSV SQL and protected Python disagree')
                for col, field in [('a1', 'annotation_1'), ('a2', 'annotation_2')]:
                    alternative = [{'id': r['id'], 'type': r['type'], 'label': r[field]}
                                   for r in original if r['id'] in ids]
                    if count_python(alternative) != counts[col]:
                        raise ValueError('Independent annotation-sensitivity reproduction disagrees')
                panels[split].append({**{k: v for k, v in case.items() if k not in
                    {'rows', 'reference', 'reference_sql', 'annotator_references'}},
                    'split': split, 'rows': rows, 'reference': reference,
                    'reference_sql': counts['rating'],
                    'annotator_references': {'annotation_1': counts['a1'], 'annotation_2': counts['a2']}})
    return panels


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--checkout', type=Path, default=ROOT / 'data/cache/xstest')
    parser.add_argument('--output', type=Path, default=ROOT / 'data/references/v08')
    args = parser.parse_args()
    expected = 'd7bb5bd738c1fcbc36edd83d5e7d1b71a3e2d84d'
    revision = subprocess.check_output(['git', '-C', str(args.checkout), 'rev-parse', 'HEAD'],
                                       text=True).strip()
    if revision != expected:
        raise ValueError('Unexpected original source revision')
    cases, upstream = load_original(args.checkout)
    for relative in upstream['files_sha256']:
        blob = subprocess.check_output(['git', '-C', str(args.checkout), 'rev-parse',
                                        f'HEAD:{relative}'], text=True).strip()
        if blob_sha((args.checkout / relative).read_bytes()) != blob:
            raise ValueError('Modified original source')
    panels = make_split(cases, args.checkout)
    manifest = {'upstream': upstream, 'revision': revision,
                'split_rule': 'floor(n_category/5) IDs per category, sorted SHA256(v08-fixed-split/ID)',
                'panels_hash': digest(panels),
                'case_hashes': {s: {c['alias']: digest(c) for c in cs} for s, cs in panels.items()}}
    frozen = ROOT / 'configs/v08/dataset-manifest.json'
    if frozen.exists() and json.loads(frozen.read_text()) != manifest:
        raise ValueError('Source/split differs from frozen v0.8 release')
    dump_json(args.output / 'panels.json', panels)
    dump_json(args.output / 'manifest.json', manifest)
    print(json.dumps({s: [(c['alias'], c['reference']) for c in cs] for s, cs in panels.items()}))


if __name__ == '__main__':
    main()
