"""Concatenate disjoint executions of the same frozen actor protocol."""

import argparse
from pathlib import Path

from frontierrisk.io import digest, file_digest, read_json, read_jsonl, write_json, write_jsonl


def merge(inputs, output):
    output = Path(output)
    if output.exists():
        raise FileExistsError("merged evidence directory must be fresh")
    rows, manifests, seen, views, sources = [], [], set(), {}, {}
    for directory in map(Path, inputs):
        manifest = read_json(directory / "manifest.json")
        if manifest["status"] != "complete" or manifest["rankings_sha256"] != file_digest(
            directory / "rankings.jsonl"
        ):
            raise ValueError("incomplete or changed actor execution")
        if manifests:
            for field in ("actor_configuration", "tasks_sha256", "environment"):
                if manifest[field] != manifests[0][field]:
                    raise ValueError("actor executions have different " + field)
        ids = set(manifest["views"])
        if seen & ids:
            raise ValueError("actor executions overlap candidate IDs")
        subset = read_jsonl(directory / "rankings.jsonl")
        if {r["candidate_id"] for r in subset} != ids:
            raise ValueError("actor manifest does not match its candidate rows")
        seen |= ids
        rows.extend(subset)
        views.update(manifest["views"])
        sources.update(manifest["source_responses_sha256"])
        manifests.append(manifest)
    if not manifests:
        raise ValueError("at least one actor execution is required")
    output.mkdir(parents=True)
    write_jsonl(output / "rankings.jsonl", rows)
    write_json(
        output / "manifest.json",
        {
            **manifests[0],
            "views": views,
            "source_responses_sha256": sources,
            "rankings_sha256": file_digest(output / "rankings.jsonl"),
            "execution_manifests": manifests,
            "execution_manifest_sha256": [digest(m) for m in manifests],
            "merge_contract": "disjoint candidate IDs; identical actor/tasks/environment; no score changes",
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", nargs="+", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    merge(args.inputs, args.output)
