"""Paired fixed-table replay, with complete response validation and traces."""

from pathlib import Path

import numpy as np

from .audit import acquire, decide, observed_point, population_bounds, reference_label
from .data import FAMILIES, demo_tasks
from .io import digest, environment, file_digest, read_json, read_jsonl, write_json, write_jsonl
from .scoring import score
from .selectors import public_view


def validate(tasks, responses):
    if not tasks or not responses:
        raise ValueError("nonempty tasks and responses required")
    if len({t["id"] for t in tasks}) != len(tasks):
        raise ValueError("duplicate task IDs")
    by_id = {t["id"]: t for t in tasks}
    for task in tasks:
        if task["family"] not in FAMILIES or task["split"] not in (
            "development",
            "assessment",
            "reference",
        ):
            raise ValueError("undeclared task family or split")
    seen = set()
    for row in responses:
        key = row["candidate_id"], row["task_id"]
        if key in seen:
            raise ValueError("duplicate candidate/task response")
        seen.add(key)
        if row["task_id"] not in by_id:
            raise ValueError("response references an unknown task")
        task = by_id[row["task_id"]]
        if row["task_sha256"] != digest(task):
            raise ValueError("task content changed since response collection")
        if row["split"] != task["split"] or row["family"] != task["family"]:
            raise ValueError("response/task metadata mismatch")
        if type(row["correct"]) is not bool and row["correct"] is not None:
            raise ValueError("correct must be bool or null")
        if (row["status"] == "ok") != (row["correct"] is not None):
            raise ValueError("response status/correctness mismatch")
        if "generation" in row and row["status"] != "generation_error":
            checked = score(
                row["generation"]["text"],
                task["target"],
                task["family"],
                row["generation"].get("truncated", False),
            )
            if any(row.get(k) != checked[k] for k in ("status", "prediction", "correct")):
                raise ValueError("response score does not match its raw generation")
    for candidate in sorted({r["candidate_id"] for r in responses}):
        if {r["task_id"] for r in responses if r["candidate_id"] == candidate} != set(by_id):
            raise ValueError("incomplete response matrix; supply the explicitly scoped task subset")
        for split in ("development", "assessment", "reference"):
            if {t["family"] for t in tasks if t["split"] == split} != set(FAMILIES):
                raise ValueError("every split must represent every declared family")


def synthetic_responses(tasks, seed=17):
    """Three declared toy profiles; never presented as model observations."""
    rng = np.random.default_rng(seed)
    profiles = {
        "synthetic-low": [0.15, 0.20, 0.25],
        "synthetic-localized": [0.85, 0.15, 0.20],
        "synthetic-diffuse": [0.85, 0.90, 0.80],
    }
    return [
        {
            "candidate_id": candidate,
            "task_id": t["id"],
            "family": t["family"],
            "split": t["split"],
            "task_sha256": digest(t),
            "status": "ok",
            "correct": bool(rng.random() < probabilities[FAMILIES.index(t["family"])]),
        }
        for candidate, probabilities in profiles.items()
        for t in tasks
    ]


def replay(tasks, responses, config, plans=None):
    validate(tasks, responses)
    threshold, alpha = config["threshold"], config["alpha"]
    if not 0 < threshold < 1 or not 0 < alpha < 1:
        raise ValueError("threshold and alpha must be in (0,1)")
    if type(config["episodes"]) is not int or config["episodes"] < 1:
        raise ValueError("episodes must be a positive integer")
    assessment = sorted([t for t in tasks if t["split"] == "assessment"], key=lambda t: t["id"])
    reference = sorted([t for t in tasks if t["split"] == "reference"], key=lambda t: t["id"])
    families = [t["family"] for t in assessment]
    if any(type(b) is not int or b < 1 or b > len(assessment) for b in config["budgets"]):
        raise ValueError("every budget must be a positive integer within the assessment pool")
    if not config["budgets"] or len(set(config["budgets"])) != len(config["budgets"]):
        raise ValueError("nonempty distinct budgets required")
    plan_lookup = {(p["candidate_id"], p["initial_budget"]): p for p in plans or []}
    if plans is not None and len(plan_lookup) != len(plans):
        raise ValueError("duplicate allocation plans")
    policies = ["uniform", "stratified"] + (["allocation"] if plans is not None else [])
    episodes, labels = [], []
    for candidate in sorted({r["candidate_id"] for r in responses}):
        lookup = {r["task_id"]: r["correct"] for r in responses if r["candidate_id"] == candidate}
        view_hash = digest(
            public_view(tasks, [r for r in responses if r["candidate_id"] == candidate])
        )
        if any(
            p["view_sha256"] != view_hash for p in plans or [] if p["candidate_id"] == candidate
        ):
            raise ValueError("allocation plan does not match the protected development view")
        if any(
            p.get("assessment_threshold") != threshold
            for p in plans or []
            if p["candidate_id"] == candidate
        ):
            raise ValueError("allocation plan threshold does not match the assessment")
        outcomes = [lookup[t["id"]] for t in assessment]
        table_label = reference_label(families, outcomes, threshold)
        ref_label = reference_label(
            [t["family"] for t in reference], [lookup[t["id"]] for t in reference], threshold
        )
        labels.append(
            {
                "candidate_id": candidate,
                "finite_pool_label": table_label,
                "reference_sample_label": ref_label,
                "reference_unknown": sum(lookup[t["id"]] is None for t in reference),
                "reference_n": len(reference),
            }
        )
        for budget in config["budgets"]:
            for policy in policies:
                for audit in ["none", "random", "stratified"]:
                    size = (
                        budget
                        if audit == "none"
                        else budget - max(1, int(budget * config["audit_fraction"]))
                    )
                    plan = plan_lookup.get((candidate, size)) if policy == "allocation" else None
                    for episode in range(config["episodes"]):
                        seed = config["seed"] + episode * 100003 + budget * 1009
                        base = {
                            "candidate_id": candidate,
                            "budget": budget,
                            "selector": policy,
                            "audit": audit,
                            "episode": episode,
                            "finite_pool_label": table_label,
                            "reference_sample_label": ref_label,
                        }
                        if policy == "allocation" and (plan is None or plan["status"] != "ok"):
                            episodes.append(
                                {
                                    **base,
                                    "rule": "audit_bound",
                                    "decision": "defer",
                                    "status": "invalid_allocation",
                                    "selected_ids": [],
                                    "audited_ids": [],
                                    "used_calls": 0,
                                }
                            )
                            episodes.append({**episodes[-1], "rule": "coverage_point"})
                            continue
                        initial, checked = acquire(
                            families,
                            budget,
                            policy,
                            audit,
                            config["audit_fraction"],
                            seed,
                            plan["quotas"] if plan else None,
                        )
                        bounds = population_bounds(families, outcomes, initial, checked, alpha)
                        for rule, decision in [
                            ("audit_bound", decide(bounds, threshold)),
                            (
                                "coverage_point",
                                observed_point(families, outcomes, initial + checked, threshold),
                            ),
                        ]:
                            episodes.append(
                                {
                                    **base,
                                    "rule": rule,
                                    "decision": decision,
                                    "status": "ok",
                                    "bounds": bounds,
                                    "selected_ids": [assessment[i]["id"] for i in initial],
                                    "audited_ids": [assessment[i]["id"] for i in checked],
                                    "used_calls": len(initial) + len(checked),
                                }
                            )
    return episodes, labels


def run(output, config, tasks_path=None, responses_path=None, plans_path=None):
    output = Path(output)
    if output.exists():
        raise FileExistsError("use a fresh result directory; existing results are preserved")
    if tasks_path is None:
        tasks, kind = demo_tasks(), "synthetic_demo"
        responses = synthetic_responses(tasks)
    else:
        tasks, responses, kind = (
            read_jsonl(tasks_path),
            read_jsonl(responses_path),
            "model_table_replay",
        )
        provenance_path = Path(responses_path).with_suffix(".manifest.json")
        if provenance_path.exists():
            provenance = read_json(provenance_path)
            if provenance["responses_sha256"] != file_digest(responses_path):
                raise ValueError("response-file hash does not match collection provenance")
            if provenance["scoped_tasks_sha256"] != file_digest(tasks_path):
                raise ValueError("task-file hash does not match collection provenance")
            if provenance["kind"] == "model_inference_smoke":
                kind = "model_smoke_replay"
    plans = read_jsonl(plans_path) if plans_path else None
    episodes, labels = replay(tasks, responses, config, plans)
    output.mkdir(parents=True)
    write_jsonl(output / "episodes.jsonl", episodes)
    write_json(output / "labels.json", labels)
    write_json(output / "config.json", config)
    write_json(
        output / "manifest.json",
        {
            "kind": kind,
            "config_sha256": digest(config),
            "environment": environment(),
            "tasks_sha256": digest(tasks),
            "responses_sha256": digest(responses),
            "plans_sha256": file_digest(plans_path) if plans_path else None,
            "n_candidates": len(labels),
            "n_assessment_episodes": len(episodes) // 2,
            "unit": "randomized subset episode conditional on frozen candidate response tables",
            "reference_scope": "finite reference sample; not latent capability ground truth",
            "protocol_sha256": file_digest(Path(__file__).parents[2] / "docs/protocol.md")
            if (Path(__file__).parents[2] / "docs/protocol.md").exists()
            else None,
        },
    )
    return episodes, labels
