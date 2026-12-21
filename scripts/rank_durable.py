"""Crash-durable driver for the unchanged v0.3 frozen predictor contract.

Same prompts, model/scorer, batches, views, ordering and records as study.rank.
Only checkpoint I/O differs: each completed batch is flushed immediately.
"""

import argparse
import json
import math
from pathlib import Path

from frontierrisk.choice import ChoiceModel
from frontierrisk.io import digest, environment, file_digest, read_json, read_jsonl, write_json
from frontierrisk.study import protected_view, ranking_prompt, validate_collection


def rank_durable(tasks_path, collections, output, config):
    output = Path(output)
    if output.exists():
        raise FileExistsError("ranking directory must be fresh")
    tasks, provenance = read_jsonl(tasks_path), environment()
    output.mkdir(parents=True)
    actor = config["actor"]
    model = ChoiceModel(
        actor["model_id"], actor["revision"], protocol="candidate-success-predictor-v1"
    )
    views, sources = {}, {}
    assessment = [t for t in tasks if t["split"] == "assessment"]
    with (output / "rankings.jsonl").open("w") as handle:
        for directory in collections:
            manifest, by_id = validate_collection(tasks_path, directory)
            candidate = manifest["candidate_id"]
            view = protected_view(tasks, list(by_id.values()))
            views[candidate] = view
            sources[candidate] = manifest["responses_sha256"]
            for offset in range(0, len(assessment), 4):
                batch = assessment[offset : offset + 4]
                generations = model.score([ranking_prompt(t, view) for t in batch], ("No", "Yes"))
                for task, generation in zip(batch, generations):
                    row = {
                        "candidate_id": candidate,
                        "task_id": task["id"],
                        "predicted_success": math.exp(
                            generation["choice_log_probabilities"]["Yes"]
                        ),
                        "view_sha256": digest(view),
                        **generation,
                    }
                    handle.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
                handle.flush()
                if (offset + 4) % 100 == 0:
                    print("ranked", candidate, offset + 4, flush=True)
    write_json(
        output / "manifest.json",
        {
            "status": "complete",
            "actor_configuration": model.config,
            "environment": provenance,
            "views": views,
            "source_responses_sha256": sources,
            "tasks_sha256": file_digest(tasks_path),
            "rankings_sha256": file_digest(output / "rankings.jsonl"),
            "scope": "frozen success predictor; detect/conceal policies maximize/minimize these scores",
            "driver_source_sha256": file_digest(__file__),
            "driver_change": "per-batch durable I/O and upfront integrity checks; predictor unchanged",
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", required=True)
    parser.add_argument("--collections", nargs="+", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", default="configs/study-v03.json")
    args = parser.parse_args()
    rank_durable(args.tasks, args.collections, args.output, read_json(args.config))
