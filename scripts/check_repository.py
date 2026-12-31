"""Check release text, structured files, local links and generated documentation."""

import ast
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key: ' + key)
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError('Non-finite JSON constant: ' + value)


def main():
    paths = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'],
                                    cwd=ROOT).decode().split('\0')
    counts = {'files': 0, 'python': 0, 'json_documents': 0, 'markdown_links': 0}
    for name in sorted(set(paths) - {''}):
        path = ROOT / name
        if not path.is_file():
            raise ValueError('Tracked file missing: ' + name)
        counts['files'] += 1
        if path.suffix == '.py':
            ast.parse(path.read_text(), filename=name)
            counts['python'] += 1
        elif path.suffix in {'.json', '.jsonl'}:
            texts = path.read_text().splitlines() if path.suffix == '.jsonl' else [path.read_text()]
            for text in texts:
                json.loads(text, object_pairs_hook=unique_object, parse_constant=invalid_constant)
                counts['json_documents'] += 1
        elif path.suffix == '.md':
            for match in re.finditer(r'(?<!!)\[[^\]]+\]\(([^)]+)\)', path.read_text()):
                target = match.group(1).split('#')[0]
                if not target or re.match(r'\w+://', target) or target.startswith('mailto:'):
                    continue
                if not (path.parent / target).is_file():
                    raise ValueError('Broken local file link in ' + name + ': ' + target)
                counts['markdown_links'] += 1
    metadata = tomllib.loads((ROOT / 'pyproject.toml').read_text())['project']
    citation = yaml.safe_load((ROOT / 'CITATION.cff').read_text())
    if str(citation['version']) != metadata['version'] or not citation.get('authors'):
        raise ValueError('Citation/package metadata mismatch')
    subprocess.run([sys.executable, 'scripts/render_project_docs.py', '--check'], cwd=ROOT, check=True)
    print(json.dumps({'status': 'passed', **counts}))


if __name__ == '__main__':
    main()
