"""Retain public responses from any attempted collection, without full-study claims."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from frontierrisk.evidence import digest  # noqa: E402
from frontierrisk.validation import validate_attempts, validate_calls  # noqa: E402


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    if not (args.run / "manifest.json").exists():
        (args.output / "status.json").write_text(json.dumps({"status": "no collection manifest"}))
        return
    manifest = json.loads((args.run / "manifest.json").read_text())
    raw_path = args.run / "raw.jsonl"
    raw = [json.loads(line) for line in raw_path.read_text().splitlines()] if raw_path.exists() else []
    calls = validate_calls(raw, manifest["config"])
    ledger_path = args.run / "raw.attempts.jsonl"
    attempts = [json.loads(line) for line in ledger_path.read_text().splitlines()] \
        if ledger_path.exists() else []
    pending = validate_attempts(attempts, calls, manifest["config"], complete=False) \
        if attempts else []
    (args.output / "attempts.jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in attempts))
    public = []
    for row in raw:
        value = {k: v for k, v in row.items() if k not in {"messages", "record_hash"}}
        value["source_record_hash"] = row["record_hash"]
        value["export_hash"] = digest(value)
        public.append(value)
    (args.output / "calls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in public))
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2))
    (args.output / "status.json").write_text(json.dumps({
        "status": "attempt checkpoint; not a complete-study result",
        "retained_calls": len(raw), "started_without_returned_response": pending,
        "attempt_ledger_available": ledger_path.exists(), "full_study_claim": False}, indent=2))


if __name__ == "__main__":
    main()
