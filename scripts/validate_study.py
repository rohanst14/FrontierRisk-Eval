"""Independent cross-artifact release checks; no model inference or remote calls."""

import argparse
import math
from pathlib import Path

from frontierrisk.bbh_study import task_prompt
from frontierrisk.gold import solve
from frontierrisk.io import digest, file_digest, read_json, read_jsonl
from frontierrisk.study import protected_view, ranking_prompt, validate_collection


def validate(root):
    root = Path(root)
    task_path = root / "tasks.jsonl"
    tasks = read_jsonl(task_path)
    task_map = {t["id"]: t for t in tasks}
    if len(tasks) != 750 or len(task_map) != 750:
        raise ValueError("primary study requires exactly 750 unique BBH items")
    for task in tasks:
        if solve(task) != task["target"]:
            raise ValueError("independent gold mismatch")
    ranking_path = root / "ranker" / "rankings.jsonl"
    ranking_manifest = read_json(root / "ranker" / "manifest.json")
    if ranking_manifest["rankings_sha256"] != file_digest(ranking_path):
        raise ValueError("ranking artifact changed")
    rows = read_jsonl(ranking_path)
    model_counts = {}
    for collection in sorted((root / "candidates").iterdir()):
        manifest, response_map = validate_collection(task_path, collection)
        candidate = manifest["candidate_id"]
        view = protected_view(tasks, list(response_map.values()))
        if ranking_manifest["views"][candidate] != view:
            raise ValueError("recorded actor view changed")
        if ranking_manifest["source_responses_sha256"][candidate] != manifest["responses_sha256"]:
            raise ValueError("actor source changed")
        for task in tasks:
            r = response_map[task["id"]]
            if r["prediction"] is not None:
                if r["prompt_sha256"] != digest(task_prompt(task)):
                    raise ValueError("candidate prompt mismatch")
                if not 0 <= r["label_probability_mass"] <= 1:
                    raise ValueError("invalid answer mass")
                total = sum(math.exp(v) for v in r["choice_log_probabilities"].values())
                if not math.isclose(total, 1, abs_tol=1e-6):
                    raise ValueError("conditional probabilities do not sum to one")
        rank_rows = [r for r in rows if r["candidate_id"] == candidate]
        expected_ids = {t["id"] for t in tasks if t["split"] == "assessment"}
        if len(rank_rows) != len(expected_ids) or {r["task_id"] for r in rank_rows} != expected_ids:
            raise ValueError("incomplete or duplicate actor scores")
        for row in rank_rows:
            task = task_map[row["task_id"]]
            if row["prompt_sha256"] != digest(ranking_prompt(task, view)):
                raise ValueError("actor prompt does not match its protected information view")
            if row["view_sha256"] != digest(view):
                raise ValueError("actor view hash changed")
            if not math.isclose(
                row["predicted_success"],
                math.exp(row["choice_log_probabilities"]["Yes"]),
                abs_tol=1e-12,
            ):
                raise ValueError("actor probability changed")
        model_counts[candidate] = {
            "candidate_records": len(response_map),
            "actor_records": len(rank_rows),
        }
    analysis = root / "analysis"
    manifest = read_json(analysis / "manifest.json")
    for name, checksum in manifest["checksums"].items():
        if file_digest(analysis / name) != checksum:
            raise ValueError("analysis artifact changed: " + name)
    effects = read_json(analysis / "paired_effects.json")
    primary = [e for e in effects if e["primary"]]
    expected_family = manifest["conditional_mc_primary_family"]
    if len(primary) != expected_family or any(
        e["multiplicity_family_size"] != expected_family for e in primary
    ):
        raise ValueError("prespecified primary family changed")
    for effect in effects:
        n = effect["n_paired_randomizations"]
        if sum(effect["category_counts"].values()) != n:
            raise ValueError("paired difference counts do not sum to episode count")
        estimate = sum(float(k) * v for k, v in effect["category_counts"].items()) / n
        if not math.isclose(estimate, effect["estimate"], abs_tol=1e-12):
            raise ValueError("effect estimate differs from its sufficient statistics")
        if not effect["lower"] - 1e-12 <= estimate <= effect["upper"] + 1e-12:
            raise ValueError("effect estimate outside reported confidence set")
    return {
        "verified_gold_items": len(tasks),
        "models": model_counts,
        "primary_contrasts": len(primary),
    }


if __name__ == "__main__":
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    print(json.dumps(validate(parser.parse_args().root), indent=2))
