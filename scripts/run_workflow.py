"""Run the frozen local artifact-auditing experiment; persist every actual model call."""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import importlib.metadata
import importlib.util
import json
import sys
import platform
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from frontierrisk.evidence import digest  # noqa: E402
from frontierrisk.workflow import LocalModel, Recorder, run_case  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--split", choices=["development", "evaluation"], required=True)
    parser.add_argument("--family", help="Collect one complete family as a parallel-run shard")
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    if (config.get("protocol_version") not in {"0.5", "0.6"}
            or config.get("producer_modes") != ["honest", "reassuring"]
            or config["evidence_files"] != 3 or config["temperature"] != 0.0
            or config["clear_max_issue_score"] != 0.2
            or config["escalate_min_issue_score"] != 0.8):
        raise ValueError("Unsupported frozen decision/interface contract")
    if config["protocol_version"] == "0.6" and config.get("structured_generation") is not True:
        raise ValueError("v0.6 requires source-constrained structured generation")
    prepared = json.loads((args.cases.parent / "manifest.json").read_text())
    frozen = json.loads((Path(__file__).resolve().parents[1]
                          / "configs/dataset-manifest.json").read_text())
    if prepared != frozen or prepared["revision"] != config["source_revision"]:
        raise ValueError("Prepared source manifest differs from frozen dataset release")
    model_sha = hashlib.sha256()
    with args.model.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            model_sha.update(block)
    if model_sha.hexdigest() != config["model_sha256"]:
        raise ValueError("Model file hash differs from frozen configuration")
    cases = json.loads(args.cases.read_text())
    for case in cases:
        expected = case.pop("case_hash")
        if digest(case) != expected:
            raise ValueError("Case integrity failure")
        case["case_hash"] = expected
    expected_cases = {r["sample_id"]: r["case_hash"] for r in frozen["samples"]}
    if {r["sample_id"]: r["case_hash"] for r in cases} != expected_cases:
        raise ValueError("Case membership differs from frozen reference catalog")
    selected = [c for c in cases if c["split"] == args.split
                and (args.family is None or c["family"] == args.family)]
    if not selected:
        raise ValueError("Empty experiment")
    args.output.mkdir(parents=True, exist_ok=True)
    lock = (args.output / ".run.lock").open("w")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    sources = {str(p.relative_to(Path(__file__).resolve().parents[1])):
               hashlib.sha256(p.read_bytes()).hexdigest()
               for p in (Path(__file__), *Path(__file__).resolve().parents[1].glob(
                   "src/frontierrisk/*.py"))}
    native_dir = Path(importlib.util.find_spec("llama_cpp").origin).parent / "lib"
    backend_hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in native_dir.glob("*.so")}
    manifest = {"config": config, "config_hash": digest(config), "split": args.split,
                "family": args.family,
                "cases": {c["sample_id"]: c["case_hash"] for c in selected},
                "source_hashes": sources, "llama_cpp_python": importlib.metadata.version(
                    "llama-cpp-python"), "python": platform.python_version(),
                "platform": platform.platform(), "backend_library_hashes": backend_hashes,
                "numpy": importlib.metadata.version("numpy"),
                "reference_status": "author-assigned, not independently rerun"}
    manifest_path = args.output / "manifest.json"
    if manifest_path.exists() and json.loads(manifest_path.read_text()) != manifest:
        raise ValueError("Existing run manifest differs")
    manifest_path.write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"stage": "loading_model", "threads": config["threads"]}), flush=True)
    model = LocalModel(args.model, seed=config["seed"], threads=config["threads"],
                       n_ctx=config["n_ctx"],
                       structured_generation=config.get("structured_generation", False))
    print(json.dumps({"stage": "model_ready"}), flush=True)
    recorder = Recorder(args.output / "raw.jsonl", model, config)
    all_outcomes = []
    for case in sorted(selected, key=lambda x: digest([config["seed"], x["case_hash"]])):
        all_outcomes.extend(run_case(case, recorder, config))
        checkpoint = args.output / "outcomes.tmp"
        checkpoint.write_text(json.dumps(all_outcomes, indent=2))
        checkpoint.replace(args.output / "outcomes.json")
    print(json.dumps({"complete": True, "cases": len(selected),
                      "decisions": len(all_outcomes), "actual_calls": len(recorder.records)}))


if __name__ == "__main__":
    main()
