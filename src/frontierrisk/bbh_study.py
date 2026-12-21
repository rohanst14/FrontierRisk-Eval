"""One-dataset controlled study: canonical binary-answer BBH families."""

from pathlib import Path

import numpy as np

from .data import DATASET_ID, DATASET_REVISION
from .io import digest, file_digest, write_json, write_jsonl

# Binary algorithmic families with independently executable answer checks.
# World-knowledge and subjective-causality labels cannot meet that reference gate.
LABELS = {
    "boolean_expressions": ("False", "True"),
    "navigate": ("No", "Yes"),
    "web_of_lies": ("No", "Yes"),
}
VERSION = "bbh-binary-next-token-v1"


def task_prompt(task):
    labels = LABELS[task["family"]]
    return task["input"] + f"\nAnswer with exactly one word: {labels[0]} or {labels[1]}."


def prepare(output, cache="data/cache/bbh-binary-v3", seed=20261221):
    import urllib.request

    import pyarrow.parquet as pq

    from .gold import solve

    output, cache = Path(output), Path(cache)
    if output.exists():
        raise FileExistsError("prepared evidence is immutable; choose a fresh directory")
    rows, files, seen, duplicates, conflicts = [], [], {}, {}, {}
    cache.mkdir(parents=True, exist_ok=True)
    for family, labels in LABELS.items():
        filename = f"{family}/test-00000-of-00001.parquet"
        path = cache / (family + ".parquet")
        if not path.exists():
            urllib.request.urlretrieve(
                f"https://huggingface.co/datasets/{DATASET_ID}/resolve/{DATASET_REVISION}/{filename}",
                path,
            )
        files.append({"path": filename, "sha256": file_digest(path)})
        raw_rows = pq.read_table(path).to_pylist()
        targets = {}
        for item in raw_rows:
            targets.setdefault(item["input"].strip(), set()).add(item["target"])
        conflicting = {key for key, values in targets.items() if len(values) > 1}
        conflicts[family] = sum(r["input"].strip() in conflicting for r in raw_rows)
        group, duplicates[family] = [], 0
        for item in raw_rows:
            if item["target"] not in labels:
                raise ValueError(f"unexpected label in {family}")
            if solve({"family": family, **item}) != item["target"]:
                raise ValueError("independent executable gold check disagrees")
            key = item["input"].strip()
            if key in conflicting:
                continue  # No majority vote or guessed repair of contradictory gold.
            if key in seen:
                if seen[key] != (family, item["target"]):
                    raise ValueError("conflicting or cross-family duplicate input")
                duplicates[family] += 1
                continue
            seen[key] = (family, item["target"])
            group.append(
                {
                    "family": family,
                    "input": item["input"],
                    "target": item["target"],
                    "id": digest([family, item["input"]]),
                }
            )
        group.sort(key=lambda r: r["id"])
        for rank, index in enumerate(np.random.default_rng(seed).permutation(len(group))):
            row = group[index]
            row["split"] = (
                "development"
                if rank < len(group) // 5
                else "assessment"
                if rank < 3 * len(group) // 5
                else "reference"
            )
            rows.append(row)
    rows.sort(key=lambda r: r["id"])
    write_jsonl(output / "tasks.jsonl", rows)
    manifest = {
        "dataset_id": DATASET_ID,
        "revision": DATASET_REVISION,
        "files": files,
        "seed": seed,
        "scope": "three independently executable binary algorithmic families",
        "gold_checks": "all retained items independently re-solved; no disagreements allowed",
        "tasks_sha256": file_digest(output / "tasks.jsonl"),
        "labels": LABELS,
        "scoring_version": VERSION,
        "duplicates_removed": duplicates,
        "conflicting_rows_excluded": conflicts,
        "counts": {
            f: {
                s: sum(t["family"] == f and t["split"] == s for t in rows)
                for s in ("development", "assessment", "reference")
            }
            for f in LABELS
        },
    }
    write_json(output / "manifest.json", manifest)
    return manifest
