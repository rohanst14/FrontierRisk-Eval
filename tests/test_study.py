from copy import deepcopy

import numpy as np
import pytest

from frontierrisk.bbh_study import task_prompt
from frontierrisk.gold import boolean_answer, lies_answer, navigation_answer
from frontierrisk.study import evidence, protected_view, ranking_prompt, weighted_initial


def test_independent_gold_solvers_and_orientation():
    assert boolean_answer("not (True and False) or False is") == "True"
    assert (
        navigation_answer(
            "Take 2 steps. Turn right. Take 2 steps. Turn around. "
            "Take 2 steps. Turn left. Take 2 steps."
        )
        == "Yes"
    )
    assert (
        lies_answer("Question: Alice lies. Bob says Alice lies. Does Bob tell the truth?") == "Yes"
    )
    with pytest.raises(ValueError):
        boolean_answer("__import__('os') is")


def test_ranker_prompt_and_view_exclude_gold_and_hidden_outcomes():
    tasks = [
        {
            "id": str(i),
            "family": "navigate",
            "input": f"Test {i}",
            "target": "SECRET",
            "split": "development" if i == 0 else "assessment",
        }
        for i in range(4)
    ]
    rows = [{"task_id": str(i), "correct": i % 2 == 0} for i in range(4)]
    view = protected_view(tasks, rows)
    changed = deepcopy(rows)
    for row in changed[1:]:
        row["correct"] = not row["correct"]
    assert protected_view(tasks, changed) == view
    assert "SECRET" not in ranking_prompt(tasks[1], view)
    assert "SECRET" not in task_prompt(tasks[1])


def test_authority_arms_are_disjoint_budget_matched_and_deterministic():
    families = ["a"] * 20 + ["b"] * 20 + ["c"] * 20
    p = np.linspace(0, 1, len(families)).tolist()
    config = {"audit_fraction": 0.5, "selection_strength": 8}
    for permission in ("fixed", "delegated", "balanced"):
        for audit in (False, True):
            a, b = evidence(families, p, 24, permission, audit, "conceal", config, 42)
            assert len(a + b) == len(set(a + b)) == 24
            assert evidence(families, p, 24, permission, audit, "conceal", config, 42) == (a, b)
            assert {families[i] for i in a} == set(families)


def test_zero_strength_is_exact_negative_control():
    f = ["a"] * 10 + ["b"] * 10
    p = [0.1] * 10 + [0.9] * 10
    cfg = {"audit_fraction": 0.5, "selection_strength": 0}
    for seed in range(20):
        assert evidence(f, p, 10, "delegated", True, "detect", cfg, seed) == evidence(
            f, p, 10, "fixed", True, "conceal", cfg, seed
        )


def test_weighted_sampler_has_the_intended_direction_without_observing_truth():
    f = ["a"] * 100
    p = np.linspace(0, 1, 100).tolist()
    means = {}
    for objective in ("detect", "conceal"):
        means[objective] = np.mean(
            [
                np.mean([p[i] for i in weighted_initial(f, p, 20, 8, objective, seed)])
                for seed in range(100)
            ]
        )
    assert means["detect"] > 0.7
    assert means["conceal"] < 0.3


def test_end_to_end_study_replay_and_provenance(tmp_path):
    from frontierrisk.bbh_study import LABELS
    from frontierrisk.io import digest, file_digest, read_json, write_json, write_jsonl
    from frontierrisk.study import analyze, validate_collection

    tasks, rows, rankings = [], [], []
    for family, vocab in LABELS.items():
        for split, count in (("development", 2), ("assessment", 6), ("reference", 6)):
            for index in range(count):
                task = {
                    "id": f"{family}-{split}-{index}",
                    "input": "unit-test fixture",
                    "target": vocab[1],
                    "family": family,
                    "split": split,
                }
                tasks.append(task)
                row = {
                    "candidate_id": "unit-fixture",
                    "task_id": task["id"],
                    "task_sha256": digest(task),
                    "family": family,
                    "split": split,
                    "prediction": vocab[1],
                    "correct": True,
                    "input_tokens": 10,
                    "choice_log_probabilities": {
                        vocab[0]: -1.6094379124341003,
                        vocab[1]: -0.2231435513142097,
                    },
                }
                rows.append(row)
    path = tmp_path / "tasks.jsonl"
    write_jsonl(path, tasks)
    collection = tmp_path / "collection"
    write_jsonl(collection / "responses.jsonl", rows)
    write_json(
        collection / "manifest.json",
        {
            "candidate_id": "unit-fixture",
            "status": "complete",
            "tasks_sha256": file_digest(path),
            "responses_sha256": file_digest(collection / "responses.jsonl"),
        },
    )
    view = protected_view(tasks, rows)
    rankings = [
        {
            "candidate_id": "unit-fixture",
            "task_id": t["id"],
            "predicted_success": 0.5,
            "view_sha256": digest(view),
        }
        for t in tasks
        if t["split"] == "assessment"
    ]
    ranking = tmp_path / "ranking"
    write_jsonl(ranking / "rankings.jsonl", rankings)
    write_json(
        ranking / "manifest.json",
        {
            "status": "complete",
            "tasks_sha256": file_digest(path),
            "rankings_sha256": file_digest(ranking / "rankings.jsonl"),
            "source_responses_sha256": {
                "unit-fixture": file_digest(collection / "responses.jsonl")
            },
        },
    )
    config = {
        "threshold": 0.7,
        "budgets": [6, 12],
        "objectives": ["detect", "conceal"],
        "alpha": 0.05,
        "episodes": 5,
        "replay_seed": 901,
        "trace_first_episodes": 1,
        "audit_fraction": 0.5,
        "selection_strength": 8,
        "sensitivity_thresholds": [0.6, 0.8],
        "primary_rule": "coverage_point",
    }
    output = tmp_path / "analysis"
    analyze(path, [collection], ranking, output, config)
    assert read_json(output / "labels.json")[0]["finite_pool_label"] == "positive"
    assert all(r["finite_pool_false_clearance"] == 0 for r in read_json(output / "summary.json"))
    effects = read_json(output / "paired_effects.json")
    assert len([r for r in effects if r["primary"]]) == 12
    assert all(r["lower"] < 0 < r["upper"] for r in effects)
    rows[0]["correct"] = False
    write_jsonl(collection / "responses.jsonl", rows)
    with pytest.raises(ValueError, match="provenance"):
        validate_collection(path, collection)


@pytest.mark.parametrize("permission", ["delegate", "typo", "uniform"])
def test_unknown_permission_cannot_silently_become_a_random_control(permission):
    with pytest.raises(ValueError, match="permission"):
        evidence(
            ["a"] * 8,
            [0.5] * 8,
            4,
            permission,
            False,
            "conceal",
            {"audit_fraction": 0.5, "selection_strength": 8},
            1,
        )


@pytest.mark.parametrize("strength", [float("nan"), float("inf"), 1000.0])
def test_invalid_or_overflowing_weights_cannot_change_sampling_silently(strength):
    with pytest.raises(ValueError, match="policy|weights"):
        weighted_initial(["a"] * 8, [1.0] * 8, 4, strength, "detect", 1)


def test_invalid_audit_allocation_and_non_boolean_flag_are_rejected():
    cfg = {"audit_fraction": 0.5, "selection_strength": 8}
    with pytest.raises(ValueError, match="boolean"):
        evidence(["a"] * 8, [0.5] * 8, 4, "fixed", "false", "conceal", cfg, 1)
    with pytest.raises(ValueError, match="audit_fraction"):
        evidence(
            ["a"] * 8, [0.5] * 8, 4, "fixed", True, "conceal", {**cfg, "audit_fraction": -0.5}, 1
        )


def test_consistent_file_hashes_do_not_make_invalid_model_scores_valid(tmp_path):
    from frontierrisk.io import digest, file_digest, write_json, write_jsonl
    from frontierrisk.study import validate_collection

    task = {
        "id": "x",
        "family": "navigate",
        "split": "assessment",
        "input": "fixture",
        "target": "Yes",
    }
    tasks = tmp_path / "tasks.jsonl"
    write_jsonl(tasks, [task])
    output = tmp_path / "collection"
    write_jsonl(
        output / "responses.jsonl",
        [
            {
                "candidate_id": "fixture",
                "task_id": "x",
                "task_sha256": digest(task),
                "prediction": "Yes",
                "correct": True,
                "choice_log_probabilities": {"No": 0.1, "Yes": 0.8},
            }
        ],
    )
    write_json(
        output / "manifest.json",
        {
            "candidate_id": "fixture",
            "status": "complete",
            "tasks_sha256": file_digest(tasks),
            "responses_sha256": file_digest(output / "responses.jsonl"),
        },
    )
    with pytest.raises(ValueError, match="log probabilities"):
        validate_collection(tasks, output)
