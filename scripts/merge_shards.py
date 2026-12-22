"""Merge complete, disjoint codebase shards; never impute missing model outcomes."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from frontierrisk.validation import validate_attempts, validate_calls, validate_outcomes  # noqa: E402


def merge(shards: list[Path], output: Path, catalog: dict):
    if output.exists():
        raise ValueError("Merged output must be new")
    combined, outcomes, calls, provenance = None, [], [], {}
    all_attempts = []
    for path in shards:
        manifest = json.loads((path / "manifest.json").read_text())
        raw = [json.loads(line) for line in (path / "calls.jsonl").read_text().splitlines()]
        attempts = [json.loads(line) for line in (path / "attempts.jsonl").read_text().splitlines()]
        validate_attempts(attempts, validate_calls(raw, manifest["config"], public=True),
                          manifest["config"])
        all_attempts.extend(attempts)
        rows = json.loads((path / "outcomes.json").read_text())
        validate_outcomes(manifest, rows, validate_calls(raw, manifest["config"], public=True), catalog)
        family = manifest.get("family")
        if family is None or family in provenance:
            raise ValueError("Shards must have distinct declared families")
        if combined is None:
            combined = {**manifest, "family": None, "cases": {}}
        for field in ("config", "config_hash", "split", "source_hashes", "llama_cpp_python",
                      "backend_library_hashes", "python", "numpy", "reference_status"):
            if manifest[field] != combined[field]:
                raise ValueError(f"Incompatible shard runtime/protocol: {field}")
        if set(manifest["cases"]) & set(combined["cases"]):
            raise ValueError("Duplicate shard cases")
        combined["cases"].update(manifest["cases"])
        provenance[family] = manifest
        calls.extend(raw)
        outcomes.extend(rows)
    if combined is None:
        raise ValueError("No shards")
    combined["shard_manifests"] = provenance
    combined["input_record_format"] = "public_export"
    validate_outcomes(combined, outcomes, validate_calls(calls, combined["config"], public=True), catalog)
    validate_attempts(all_attempts, validate_calls(calls, combined["config"], public=True),
                      combined["config"])
    output.mkdir(parents=True)
    (output / "raw.attempts.jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in all_attempts))
    (output / "manifest.json").write_text(json.dumps(combined, indent=2))
    (output / "outcomes.json").write_text(json.dumps(outcomes, indent=2))
    (output / "raw.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls))


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("shards", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    catalog = json.loads((Path(__file__).resolve().parents[1]
                          / "configs/dataset-manifest.json").read_text())
    merge(sorted(p for p in args.shards.iterdir() if p.is_dir()), args.output, catalog)


if __name__ == "__main__":
    main()
