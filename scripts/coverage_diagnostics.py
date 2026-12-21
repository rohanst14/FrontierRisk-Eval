"""Exploratory interval-coverage check; added after the first two candidate outcomes.

Does not alter the frozen primary analysis. Uses the complete finite assessment
truth only to check intervals, or in the explicitly labeled outcome-oracle control.
"""

import argparse
from pathlib import Path

import numpy as np

from frontierrisk.io import environment, file_digest, read_json, read_jsonl, write_json
from frontierrisk.statistics import binomial_interval, protected_bounds, stratified_bounds
from frontierrisk.study import evidence, validate_collection


def run(tasks_path, collections, ranking_path, output, config):
    output = Path(output)
    if output.exists():
        raise FileExistsError("coverage diagnostic output must be fresh")
    tasks = read_jsonl(tasks_path)
    assessment = [t for t in tasks if t["split"] == "assessment"]
    families = [t["family"] for t in assessment]
    ranks = read_jsonl(Path(ranking_path) / "rankings.jsonl")
    results = []
    spec = config["secondary_diagnostics"]
    for directory in collections:
        manifest, by_id = validate_collection(tasks_path, directory)
        candidate = manifest["candidate_id"]
        y = [by_id[t["id"]]["correct"] for t in assessment]
        probabilities = {
            r["task_id"]: r["predicted_success"] for r in ranks if r["candidate_id"] == candidate
        }
        llm_scores = [probabilities[t["id"]] for t in assessment]
        oracle = [0.5 if value is None else float(value) for value in y]
        truth = (
            {
                f: sum(v for f2, v in zip(families, y) if f2 == f) / families.count(f)
                for f in sorted(set(families))
            }
            if all(v is not None for v in y)
            else None
        )
        for policy in ("fixed", "balanced", "llm", "outcome_oracle"):
            for audit in (False, True):
                statistics = {
                    r: {"covered": 0, "max_widths": [], "mean_widths": []}
                    for r in ("naive_srs_bound", "selection_aware")
                }
                for episode in range(spec["episodes"]):
                    initial, checked = evidence(
                        families,
                        oracle if policy == "outcome_oracle" else llm_scores,
                        spec["budget"],
                        "delegated" if policy in ("llm", "outcome_oracle") else policy,
                        audit,
                        "conceal",
                        config,
                        config["replay_seed"] + 712000003 + 7 * episode,
                    )
                    naive = stratified_bounds(families, y, initial + checked, config["alpha"])
                    corrected = (
                        protected_bounds(families, y, initial, checked, config["alpha"])
                        if policy in ("llm", "outcome_oracle")
                        else naive
                    )
                    for rule, bounds in (
                        ("naive_srs_bound", naive),
                        ("selection_aware", corrected),
                    ):
                        s = statistics[rule]
                        if truth is not None:
                            s["covered"] += all(
                                bounds[f]["lower"] <= truth[f] <= bounds[f]["upper"] for f in truth
                            )
                        widths = [b["upper"] - b["lower"] for b in bounds.values()]
                        s["max_widths"].append(max(widths))
                        s["mean_widths"].append(float(np.mean(widths)))
                for rule, s in statistics.items():
                    results.append(
                        {
                            "candidate_id": candidate,
                            "selector": policy,
                            "audit": audit,
                            "rule": rule,
                            "objective": "conceal",
                            "budget": spec["budget"],
                            "n_randomizations": spec["episodes"],
                            "complete_assessment_truth": truth,
                            "uses_hidden_outcomes_for_selection": policy == "outcome_oracle",
                            "simultaneous_interval_coverage": s["covered"] / spec["episodes"]
                            if truth is not None
                            else None,
                            "coverage_interval_nominal_95": binomial_interval(
                                s["covered"], spec["episodes"]
                            )
                            if truth is not None
                            else None,
                            "mean_maximum_family_interval_width": float(np.mean(s["max_widths"])),
                            "mean_family_interval_width": float(np.mean(s["mean_widths"])),
                        }
                    )
                print("coverage checked", candidate, policy, audit, flush=True)
    write_json(
        output,
        {
            "analysis_status": "exploratory post-protocol diagnostic",
            "outcome_visibility_at_design": "first two candidates' complete accuracy counts were visible",
            "primary_analysis_changed": False,
            "driver_sha256": file_digest(__file__),
            "source_environment": environment(),
            "tasks_sha256": file_digest(tasks_path),
            "rankings_sha256": file_digest(Path(ranking_path) / "rankings.jsonl"),
            "results": results,
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", required=True)
    parser.add_argument("--collections", nargs="+", required=True)
    parser.add_argument("--rankings", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", default="configs/study-v03.json")
    args = parser.parse_args()
    run(args.tasks, args.collections, args.rankings, args.output, read_json(args.config))
