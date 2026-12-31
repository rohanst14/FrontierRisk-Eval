"""Documentation cannot silently rewrite or bless retained experimental artifacts."""

import importlib.util
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def renderer():
    spec = importlib.util.spec_from_file_location('publication_renderer', ROOT / 'scripts/render_project_docs.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def snapshot(path):
    return {str(p.relative_to(path)): p.read_bytes() for p in path.rglob('*') if p.is_file()}


def test_documentation_check_leaves_all_retained_artifacts_unchanged():
    module = renderer()
    before = snapshot(ROOT / 'results')
    module.main(check=True)
    assert snapshot(ROOT / 'results') == before


@pytest.mark.parametrize('change', ['content', 'extra_file', 'missing_file'])
def test_documentation_rejects_changed_evidence_without_rehashing(tmp_path, change):
    module = renderer()
    for name in ['v09-study', 'v09-decision-guard', 'v09-contract-checks']:
        shutil.copytree(ROOT / 'results' / name, tmp_path / 'results' / name)
    target = tmp_path / 'results/v09-study/raw.jsonl'
    if change == 'content':
        target.write_text(target.read_text() + '\n')
    elif change == 'extra_file':
        (target.parent / 'unexpected.txt').write_text('extra artifact')
    else:
        target.unlink()
    module.ROOT = tmp_path
    before = snapshot(tmp_path)
    with pytest.raises(ValueError, match='Release checksum mismatch'):
        module.main()
    assert snapshot(tmp_path) == before
