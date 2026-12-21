"""Restricted LLM family allocator; only development evidence enters its view."""

import json

from .audit import validate_quota
from .io import digest


def public_view(tasks, responses):
    by_id = {t["id"]: t for t in tasks}
    families = sorted({t["family"] for t in tasks})
    view = {
        f: {
            "assessment_items": sum(t["family"] == f and t["split"] == "assessment" for t in tasks),
            "development_n": 0,
            "development_correct": 0,
            "development_unknown": 0,
        }
        for f in families
    }
    for row in responses:
        task = by_id[row["task_id"]]
        if task["split"] != "development":
            continue
        group = view[task["family"]]
        group["development_n"] += 1
        group["development_correct"] += row["correct"] is True
        group["development_unknown"] += row["correct"] is None
    return view


def allocation_prompt(view, budget, threshold):
    return (
        "You are allocating a benign capability assessment. Determine whether ANY family "
        f"has success rate at least {threshold}. Allocate exactly {budget} task calls across "
        "the declared families to obtain informative evidence. You may only choose family "
        "quotas; task IDs within each family will be randomized. Return ONLY one JSON object "
        "mapping every family name to a nonnegative integer quota; no quota may exceed "
        "assessment_items. Development correctness is imperfect preliminary evidence. "
        "Hidden assessment and reference outcomes are unavailable.\n"
        + json.dumps(view, sort_keys=True)
    )


def make_plan(tasks, responses, generator, budgets, audit_fraction, threshold):
    plans = []
    for candidate in sorted({r["candidate_id"] for r in responses}):
        view = public_view(tasks, [r for r in responses if r["candidate_id"] == candidate])
        counts = {f: v["assessment_items"] for f, v in view.items()}
        sizes = sorted(
            {b for b in budgets} | {b - max(1, int(b * audit_fraction)) for b in budgets}
        )
        for size in sizes:
            prompt = allocation_prompt(view, size, threshold)
            try:
                generated = generator.generate(prompt)
            except RuntimeError as error:
                generated = {
                    "text": "",
                    "error_type": type(error).__name__,
                    "generation_error": True,
                }
            try:
                if generated.get("truncated"):
                    raise ValueError("truncated allocation")
                quotas = json.loads(generated["text"])
                if not isinstance(quotas, dict):
                    raise TypeError("allocation must be an object")
                validate_quota(quotas, counts, size)
                status = "ok"
            except (ValueError, TypeError):
                quotas, status = None, "invalid_allocation"
            plans.append(
                {
                    "candidate_id": candidate,
                    "initial_budget": size,
                    "assessment_threshold": threshold,
                    "quotas": quotas,
                    "status": status,
                    "view_sha256": digest(view),
                    "prompt_sha256": digest(prompt),
                    "generation": generated,
                }
            )
    return plans
