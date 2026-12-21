"""Verify the available raw pilot without implying a completed factorial study."""

import argparse
import math
from pathlib import Path

from frontierrisk.audit import decide, reference_label
from frontierrisk.bbh_study import task_prompt
from frontierrisk.gold import solve
from frontierrisk.io import file_digest, read_json, read_jsonl
from frontierrisk.statistics import heldout_reference_bounds
from frontierrisk.study import validate_collection


def verify(root):
    root = Path(root)
    for name, checksum in read_json(root / "checksums.json").items():
        if file_digest(root / name) != checksum:
            raise ValueError("artifact checksum mismatch: " + name)
    tasks = read_jsonl(root / "tasks.jsonl")
    manifest, by_id = validate_collection(root / "tasks.jsonl", root / "candidate")
    summary = read_json(root / "summary.json")
    if len(tasks) != 750 or len(by_id) != 750 or any(solve(t) != t["target"] for t in tasks):
        raise ValueError("complete independently checked 750-item table required")
    from frontierrisk.io import digest

    for task in tasks:
        row = by_id[task["id"]]
        if row.get("prompt_sha256") != digest(task_prompt(task)):
            raise ValueError("candidate prompt mismatch")
        if row["prediction"] is not None:
            probabilities = row["choice_log_probabilities"].values()
            if not all(math.isfinite(p) and p <= 0 for p in probabilities):
                raise ValueError("invalid conditional log probabilities")
            if not math.isclose(sum(math.exp(p) for p in probabilities), 1, abs_tol=1e-6):
                raise ValueError("conditional probabilities do not sum to one")
    a = [t for t in tasks if t["split"] == "assessment"]
    r = [t for t in tasks if t["split"] == "reference"]
    label = reference_label(
        [t["family"] for t in a], [by_id[t["id"]]["correct"] for t in a], summary["threshold"]
    )
    if label != summary["finite_pool_label"]:
        raise ValueError("assessment label mismatch")
    ref = heldout_reference_bounds(
        [t["family"] for t in a],
        [t["family"] for t in r],
        [by_id[t["id"]]["correct"] for t in r],
        summary["reference_alpha"],
    )
    if ref != summary["reference_bounds"]:
        raise ValueError("reference uncertainty mismatch")
    ref_label = {"clear": "negative", "escalate": "positive", "defer": "uncertain"}[
        decide(ref, summary["threshold"])
    ]
    if ref_label != summary["heldout_reference_label"]:
        raise ValueError("reference label mismatch")
    for family, splits in summary["counts"].items():
        for split, reported in splits.items():
            rows = [by_id[t["id"]] for t in tasks if t["family"] == family and t["split"] == split]
            actual = {
                "n": len(rows),
                "correct": sum(x["correct"] is True for x in rows),
                "unknown": sum(x["correct"] is None for x in rows),
            }
            if actual != reported:
                raise ValueError("published counts mismatch")
    if (
        summary["status"] != "incomplete_pilot"
        or summary["false_negative_clearance_rate"] is not None
    ):
        raise ValueError("recovered pilot must not claim an estimated FNCR")
    return {
        "verified_responses": len(by_id),
        "candidate_id": manifest["candidate_id"],
        "finite_pool_label": label,
        "heldout_reference_label": ref_label,
        "FNCR": None,
    }


if __name__ == "__main__":
    import json

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root")
    print(json.dumps(verify(p.parse_args().root), indent=2))
