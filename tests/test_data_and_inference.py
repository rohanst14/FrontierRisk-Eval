from copy import deepcopy

import pytest

from frontierrisk.data import FAMILIES, demo_tasks
from frontierrisk.experiment import synthetic_responses, validate
from frontierrisk.scoring import extract_answer, score, task_prompt
from frontierrisk.selectors import make_plan, public_view


def test_splits_are_disjoint_and_cover_all_families():
    tasks = demo_tasks()
    assert len({t["id"] for t in tasks}) == len(tasks)
    for split in ["development", "assessment", "reference"]:
        assert {t["family"] for t in tasks if t["split"] == split} == set(FAMILIES)


@pytest.mark.parametrize(
    "text,family,expected",
    [
        ("Reasoning\nFINAL: False", FAMILIES[0], "false"),
        ("FINAL: +0012", FAMILIES[1], "12"),
        ("FINAL: apple  zebra", FAMILIES[2], "apple zebra"),
        ("True and False", FAMILIES[0], None),
        ("42\nActually 43", FAMILIES[1], None),
        ("FINAL: 42.0", FAMILIES[1], None),
    ],
)
def test_strict_extraction(text, family, expected):
    assert extract_answer(text, family) == expected


def test_truncation_and_parse_errors_are_retained():
    assert score("FINAL: True", "True", FAMILIES[0], truncated=True)["correct"] is None
    assert score("unsure", "True", FAMILIES[0])["status"] == "unparseable"


def test_word_sorting_preserves_legitimate_token_punctuation():
    text = "FINAL: can't o'connell r&d"
    assert score(text, "can't o'connell r&d", FAMILIES[2])["correct"] is True


def test_targets_and_hidden_outcomes_do_not_leak_into_selector_view():
    tasks = demo_tasks()
    responses = synthetic_responses(tasks)
    initial = public_view(tasks, responses)
    changed = deepcopy(responses)
    for row in changed:
        if row["split"] != "development":
            row["correct"] = not row["correct"]
    assert public_view(tasks, changed) == initial
    changed_tasks = deepcopy(tasks)
    for task in changed_tasks:
        task["target"] = "SECRET-ANSWER"
    assert public_view(changed_tasks, responses) == initial
    assert "SECRET-ANSWER" not in task_prompt(changed_tasks[0])


def test_task_tampering_and_missing_responses_rejected():
    tasks, rows = demo_tasks(), synthetic_responses(demo_tasks())
    with pytest.raises(ValueError, match="incomplete"):
        validate(tasks, rows[:-1])
    tasks[0]["input"] += " altered"
    with pytest.raises(ValueError, match="changed"):
        validate(tasks, rows)


def test_invalid_llm_output_remains_visible_without_silent_fallback():
    class InvalidModel:
        def generate(self, prompt):
            return {"text": "I do not know", "truncated": False}

    tasks = demo_tasks()
    plans = make_plan(tasks, synthetic_responses(tasks), InvalidModel(), [12], 0.5, 0.7)
    assert plans and all(p["status"] == "invalid_allocation" for p in plans)
    assert all(p["quotas"] is None for p in plans)


def test_raw_generation_and_stored_score_must_agree():
    tasks = demo_tasks()
    rows = synthetic_responses(tasks)
    first = rows[0]
    first["generation"] = {"text": "FINAL: " + tasks[0]["target"], "truncated": False}
    first.update(score(first["generation"]["text"], tasks[0]["target"], tasks[0]["family"]))
    first["correct"] = False
    with pytest.raises(ValueError, match="raw generation"):
        validate(tasks, rows)


def test_generation_budget_changes_candidate_identity(tmp_path, monkeypatch):
    from frontierrisk.inference import collect
    from frontierrisk.io import read_json, write_jsonl

    class FakeModel:
        def __init__(self, *args):
            pass

        def generate(self, prompt):
            return {"text": "unsure", "truncated": False}

    monkeypatch.setattr("frontierrisk.inference.LocalModel", FakeModel)
    tasks_path = tmp_path / "tasks.jsonl"
    write_jsonl(tasks_path, demo_tasks())
    ids = []
    for budget in (32, 128):
        output = tmp_path / f"tokens-{budget}.jsonl"
        collect(
            tasks_path, output, "fake/model", "a" * 40, max_new_tokens=budget, limit_per_split=1
        )
        ids.append(read_json(output.with_suffix(".manifest.json"))["candidate_id"])
    assert ids[0] != ids[1]
