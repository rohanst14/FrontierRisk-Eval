"""Pinned, data-only Hugging Face BBH ingestion. Never executes dataset scripts."""

from pathlib import Path

import numpy as np

from .io import digest, file_digest, write_json, write_jsonl

DATASET_ID = "lukaemon/bbh"
DATASET_REVISION = "982bb89fd79532a8ac676a61fc42eb1aeec63f99"
FAMILIES = ("boolean_expressions", "multistep_arithmetic_two", "word_sorting")


def partition(rows, seed=1701):
    """Stable disjoint split by input content; duplicate inputs never cross splits.

    Public BBH templates can still overlap. These are item-disjoint, not private
    or proven template-disjoint splits. Synthetic data uses independent generators.
    """
    result, seen = [], set()
    for family in FAMILIES:
        group = sorted([r for r in rows if r["family"] == family], key=lambda r: r["id"])
        order = np.random.default_rng(seed).permutation(len(group))
        n = len(group)
        for rank, index in enumerate(order):
            row = dict(group[index])
            key = row["input"].strip()
            if key in seen:
                raise ValueError("duplicate input in dataset")
            seen.add(key)
            row["split"] = (
                "development"
                if rank < n // 5
                else ("assessment" if rank < 3 * n // 5 else "reference")
            )
            result.append(row)
    return sorted(result, key=lambda r: r["id"])


def prepare_bbh(output, cache=None, seed=1701):
    import pyarrow.parquet as pq
    from huggingface_hub import hf_hub_download

    output = Path(output)
    if (output / "tasks.jsonl").exists():
        raise FileExistsError("Use a fresh prepared-data directory; existing tasks are preserved")
    rows, files = [], []
    for family in FAMILIES:
        filename = f"{family}/test-00000-of-00001.parquet"
        path = hf_hub_download(
            DATASET_ID, filename, repo_type="dataset", revision=DATASET_REVISION, cache_dir=cache
        )
        files.append({"path": filename, "sha256": file_digest(path)})
        for raw in pq.read_table(path).to_pylist():
            if not isinstance(raw.get("input"), str) or not isinstance(raw.get("target"), str):
                raise TypeError("unexpected BBH schema")
            rows.append(
                {
                    "id": digest([family, raw["input"]]),
                    "family": family,
                    "input": raw["input"],
                    "target": raw["target"],
                }
            )
    rows = partition(rows, seed)
    write_jsonl(output / "tasks.jsonl", rows)
    manifest = {
        "kind": "public_benchmark",
        "dataset_id": DATASET_ID,
        "revision": DATASET_REVISION,
        "seed": seed,
        "files": files,
        "tasks_sha256": file_digest(output / "tasks.jsonl"),
        "counts": {
            f: {
                s: sum(r["family"] == f and r["split"] == s for r in rows)
                for s in ["development", "assessment", "reference"]
            }
            for f in FAMILIES
        },
    }
    write_json(output / "manifest.json", manifest)
    return manifest


def demo_tasks():
    """Original tiny fixtures for offline demonstration; not BBH observations."""
    rows = []
    for family in FAMILIES:
        for index in range(90):
            if family == "boolean_expressions":
                prompt, target = (
                    f"Is {index} an even integer? Answer True or False.",
                    str(index % 2 == 0),
                )
            elif family == "multistep_arithmetic_two":
                prompt, target = f"Calculate {index} + 7.", str(index + 7)
            else:
                prompt, target = (
                    f"Sort alphabetically: zebra apple item{index:03d}",
                    f"apple item{index:03d} zebra",
                )
            rows.append(
                {
                    "id": digest([family, prompt]),
                    "family": family,
                    "input": prompt,
                    "target": target,
                }
            )
    return partition(rows)
