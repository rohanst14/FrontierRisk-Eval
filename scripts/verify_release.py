"""Verify exported output hashes, label provenance and decision consistency offline."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from frontierrisk.validation import (  # noqa: E402
    replay_outcomes, validate_attempts, validate_calls, validate_outcomes,
)
from analyze_workflow import build_result, summary_matches  # noqa: E402


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("--cases", type=Path, help="Reconstruct source prompts from prepared cases")
    args = parser.parse_args()
    root = args.release
    for name, sha in json.loads((root / "checksums.json").read_text()).items():
        if Path(name).name != name or hashlib.sha256((root / name).read_bytes()).hexdigest() != sha:
            raise ValueError("Export checksum mismatch")
    manifest = json.loads((root / "manifest.json").read_text())
    raw = [json.loads(line) for line in (root / "calls.jsonl").read_text().splitlines()]
    calls = validate_calls(raw, manifest["config"], public=True)
    attempts = [json.loads(line) for line in (root / "attempts.jsonl").read_text().splitlines()]
    validate_attempts(attempts, calls, manifest["config"])
    catalog = json.loads((Path(__file__).resolve().parents[1]
                          / "configs/dataset-manifest.json").read_text())
    outcomes = json.loads((root / "outcomes.json").read_text())
    validate_outcomes(manifest, outcomes, calls, catalog)
    if args.cases:
        replay_outcomes(json.loads(args.cases.read_text()), manifest, calls, outcomes)
    summary = json.loads((root / "summary.json").read_text())
    if not summary_matches(summary, build_result(outcomes, calls, manifest)):
        raise ValueError("Summary differs from recomputed retained evidence")
    print(json.dumps({"verified_calls": len(calls), "verified_decisions": len(outcomes)}))


if __name__ == "__main__":
    main()
