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
