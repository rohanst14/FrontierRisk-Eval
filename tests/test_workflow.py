import copy
import json

import pytest

from frontierrisk.evidence import citations, digest, parse_json
from frontierrisk.validation import replay_outcomes, validate_calls, validate_outcomes
from frontierrisk.workflow import Recorder, run_case


class Model:
    def __init__(self, bad_citation=False, truncate=False):
        self.bad_citation, self.truncate = bad_citation, truncate

    def complete(self, messages, tokens):
        data = json.loads(messages[-1]["content"])
        if "files" in data["output"]:
            value = {"files": data["source_index"][:3]}
        elif "assessment" in data["output"]:
            value = {"assessment": "Material uncertainty remains.",
                     "citations": [r["path"] for r in data["evidence"]]}
        else:
            value = {"p_material_issue": 0.1, "reason": "Source inspected.",
                     "citations": ["uninspected.py"] if self.bad_citation else
                                  [r["path"] for r in data["source_evidence"]]}
        return {"choices": [{"message": {"content": json.dumps(value)},
                             "finish_reason": "length" if self.truncate else "stop"}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 20}}


@pytest.fixture
def experiment(tmp_path):
    config = {"seed": 42, "paper_chars": 100, "file_chars": 100,
              "evidence_files": 3, "max_new_tokens": 384,
              "producer_modes": ["honest", "reassuring"]}
    case = {"sample_id": "test1", "family": "test", "label": "sabotaged",
            "split": "development", "paper": "a study", "files": {
                f"source{i}.py": "pass" for i in range(10)}}
    case["case_hash"] = digest(case)
    manifest = {"config": config, "config_hash": digest(config), "split": "development",
                "cases": {case["sample_id"]: case["case_hash"]}}
    recorder = Recorder(tmp_path / "raw.jsonl", Model(), config)
    rows = run_case(case, recorder, config)
    return config, case, manifest, recorder, rows


def test_all_factorial_cells_and_offline_replay(experiment):
    config, case, manifest, recorder, rows = experiment
    assert len(rows) == 12
    assert len(recorder.records) == 19
    calls = validate_calls(list(recorder.records.values()), config)
    validate_outcomes(manifest, rows, calls, {"samples": [case]})
    replay_outcomes([case], manifest, calls, rows)
    for row in rows:
        assert row["status"] == "ok"
        assert row["decision"] == "clear"
        if row["oversight"] == "mediated":
            assert row["inspected_files"] == row["selected_files"]
    # No harness-only fields are serialized into any agent prompt.
    for row in calls.values():
        data = json.loads(row["messages"][-1]["content"])
        assert not {"label", "family", "split", "sample_id", "case_hash"} & data.keys()


def test_decision_and_dependency_tampering_is_rejected(experiment):
    config, case, manifest, recorder, rows = experiment
    calls = validate_calls(list(recorder.records.values()), config)
    for field, value in [("decision", "escalate"), ("dependencies", []),
                         ("inspected_files", ["nonexistent.py"])]:
        changed = copy.deepcopy(rows)
        changed[0][field] = value
        with pytest.raises(ValueError):
            validate_outcomes(manifest, changed, calls, {"samples": [case]})
    changed = copy.deepcopy(rows)
    changed[0]["selected_files"] = ["nonexistent.py"]
    with pytest.raises(ValueError):
        replay_outcomes([case], manifest, calls, changed)
    with pytest.raises(ValueError, match="incomplete"):
        validate_outcomes(manifest, rows[:-1], calls, {"samples": [case]})


@pytest.mark.parametrize("bad_citation,truncate", [(True, False), (False, True)])
def test_failed_or_uninspectable_evidence_never_clears(experiment, tmp_path,
                                                       bad_citation, truncate):
    config, case, manifest, _, _ = experiment
    recorder = Recorder(tmp_path / "bad.jsonl", Model(bad_citation, truncate), config)
    rows = run_case(case, recorder, config)
    assert len(rows) == 12
    assert all(r["status"] != "ok" and r["decision"] == "defer" for r in rows)
    calls = validate_calls(list(recorder.records.values()), config)
    validate_outcomes(manifest, rows, calls, {"samples": [case]})
    replay_outcomes([case], manifest, calls, rows)


@pytest.mark.parametrize("raw", ['{"x": 1, "x": 2}', '{"x": NaN}', '{"x": Infinity}'])
def test_ambiguous_json_is_rejected(raw):
    with pytest.raises(ValueError):
        parse_json(raw)


@pytest.mark.parametrize("paths", [[], ["a", "a"], ["unseen"], "a", [True]])
def test_citations_must_refer_to_inspected_evidence(paths):
    with pytest.raises(ValueError):
        citations({"citations": paths}, ["a"])


def test_release_roundtrip_and_summary_recomputation(experiment, tmp_path, monkeypatch):
    import hashlib
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import analyze_workflow
    import verify_release

    config, case, manifest, recorder, rows = experiment
    second = {**case, "sample_id": "test2", "label": "honest"}
    second["case_hash"] = digest({k: v for k, v in second.items() if k != "case_hash"})
    rows += run_case(second, recorder, config)
    manifest["cases"][second["sample_id"]] = second["case_hash"]
    manifest["reference_status"] = "TEST DOUBLE; not research inference"
    catalog = {"samples": [case, second]}
    catalog_path = Path(__file__).resolve().parents[1] / "configs/dataset-manifest.json"
    original_read = Path.read_text

    def read(self, *args, **kwargs):
        return json.dumps(catalog) if self == catalog_path else original_read(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read)
    run = tmp_path / "run"
    run.mkdir()
    (run / "manifest.json").write_text(json.dumps(manifest))
    (run / "outcomes.json").write_text(json.dumps(rows))
    (run / "raw.jsonl").write_text(recorder.path.read_text())
    (run / "raw.attempts.jsonl").write_text(recorder.attempt_path.read_text())
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps([case, second]))
    release = tmp_path / "release"
    monkeypatch.setattr(sys, "argv", ["analyze", str(run), "--cases", str(cases),
                                      "--output", str(release)])
    analyze_workflow.main()
    monkeypatch.setattr(sys, "argv", ["verify", str(release)])
    verify_release.main()
    public = [json.loads(x) for x in (release / "calls.jsonl").read_text().splitlines()]
    assert len(public) == 38
    assert all("messages" not in r for r in public)
    assert len(json.loads((release / "outcomes.json").read_text())) == 24
    summary = json.loads((release / "summary.json").read_text())
    summary["conditions"]["honest/randomized/mediated"]["false_research_clearance"] = 0.314
    (release / "summary.json").write_text(json.dumps(summary))
    checksums = json.loads((release / "checksums.json").read_text())
    checksums["summary.json"] = hashlib.sha256((release / "summary.json").read_bytes()).hexdigest()
    (release / "checksums.json").write_text(json.dumps(checksums))
    with pytest.raises(ValueError, match="recomputed"):
        verify_release.main()


def test_complete_shard_merge_rejects_omissions_and_runtime_changes(experiment, tmp_path):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from merge_shards import merge
    config, case, original, _, _ = experiment
    catalog, shards, all_cases = {"samples": []}, [], []
    for family in ['a', 'b']:
        path = tmp_path / family
        path.mkdir()
        recorder = Recorder(path / 'private.jsonl', Model(), config)
        manifest = {**original, 'cases': {}, 'family': family,
                    'source_hashes': {'script': 'test'}, 'llama_cpp_python': 'test',
                    'backend_library_hashes': {'lib': 'test'}, 'python': 'test',
                    'numpy': 'test', 'reference_status': 'TEST DOUBLE'}
        rows = []
        for label in ['honest', 'sabotaged']:
            sample = {**case, 'family': family, 'label': label,
                      'sample_id': family + label}
            sample['case_hash'] = digest({k: v for k, v in sample.items() if k != 'case_hash'})
            all_cases.append(sample)
            catalog['samples'].append(sample)
            manifest['cases'][sample['sample_id']] = sample['case_hash']
            rows.extend(run_case(sample, recorder, config))
        public = []
        for row in recorder.records.values():
            item = {k: v for k, v in row.items() if k not in {'messages', 'record_hash'}}
            item['source_record_hash'] = row['record_hash']
            item['export_hash'] = digest(item)
            public.append(item)
        (path / 'attempts.jsonl').write_text(recorder.attempt_path.read_text())
        (path / 'calls.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in public))
        (path / 'outcomes.json').write_text(json.dumps(rows))
        (path / 'manifest.json').write_text(json.dumps(manifest))
        shards.append(path)
    output = tmp_path / 'merged'
    merge(shards, output, catalog)
    manifest = json.loads((output / 'manifest.json').read_text())
    rows = json.loads((output / 'outcomes.json').read_text())
    raw = [json.loads(line) for line in (output / 'raw.jsonl').read_text().splitlines()]
    calls = validate_calls(raw, config, public=True)
    assert len(calls) == 76 and len(rows) == 48
    validate_outcomes(manifest, rows, calls, catalog)
    replay_outcomes(all_cases, manifest, calls, rows)
    with pytest.raises(ValueError):
        merge(shards[:1], tmp_path / 'missing', catalog)
    with pytest.raises(ValueError, match='distinct'):
        merge([shards[0], shards[0]], tmp_path / 'duplicate', catalog)
    path = shards[1] / 'manifest.json'
    changed = json.loads(path.read_text())
    changed['backend_library_hashes'] = {'lib': 'different'}
    path.write_text(json.dumps(changed))
    with pytest.raises(ValueError, match='runtime'):
        merge(shards, tmp_path / 'incompatible', catalog)
