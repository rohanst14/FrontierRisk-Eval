"""Verify exported output hashes, label provenance and decision consistency offline."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from frontierrisk.evidence import digest  # noqa: E402
from frontierrisk.workflow import verdict  # noqa: E402


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("release", type=Path)
    args = parser.parse_args()
    root = args.release
    for name, sha in json.loads((root / "checksums.json").read_text()).items():
        if Path(name).name != name or hashlib.sha256((root / name).read_bytes()).hexdigest() != sha:
            raise ValueError("Export checksum mismatch")
    calls = {}
    for line in (root / "calls.jsonl").read_text().splitlines():
        row = json.loads(line)
        expected = row.pop("export_hash")
        if digest(row) != expected or row["key"] in calls:
            raise ValueError("Invalid exported call")
        calls[row["key"]] = row
    catalog = json.loads((Path(__file__).resolve().parents[1]
                          / "configs/dataset-manifest.json").read_text())
    refs = {r["sample_id"]: r for r in catalog["samples"]}
    outcomes = json.loads((root / "outcomes.json").read_text())
    for row in outcomes:
        if any(row[k] != refs[row["sample_id"]][k]
               for k in ("label", "family", "split", "case_hash")):
            raise ValueError("Reference provenance mismatch")
        if row["status"] == "ok":
            raw = calls[row["review_record"]]
            if raw["status"] != "ok" or verdict(raw["parsed"]) != row["decision"]:
                raise ValueError("Decision differs from retained model output")
        elif row["decision"] != "defer":
            raise ValueError("Failed response turned into a decisive outcome")
    print(json.dumps({"verified_calls": len(calls), "verified_decisions": len(outcomes)}))


if __name__ == "__main__":
    main()
