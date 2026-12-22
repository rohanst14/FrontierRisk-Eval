"""Finish development validation, then run frozen evaluation using free local inference.

Use --wait-development only when another process is already collecting development.
No paid service or API is called. A failed development interface gate stops evaluation.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--wait-development", action="store_true")
    parser.add_argument("--config", type=Path, default=Path("configs/asb-v06.json"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    config = json.loads(args.config.read_text())
    if config.get("protocol_version") not in {"0.5", "0.6"}:
        raise ValueError("Unsupported protocol version")
    tag = "v" + config["protocol_version"].replace(".", "")
    state = root / f"outputs/{tag}-sequence.json"
    state.parent.mkdir(parents=True, exist_ok=True)

    def status(value, **extra):
        state.write_text(json.dumps({"status": value, **extra}, indent=2) + "\n")
        print(json.dumps({"status": value, **extra}), flush=True)

    def command(script, *items):
        subprocess.run([sys.executable, str(root / "scripts" / script), *map(str, items)],
                       cwd=root, check=True)

    def analyze_and_verify(run, release):
        if not release.exists():
            command("analyze_workflow.py", run, "--output", release)
        command("verify_release.py", release, "--cases", root / "data/prepared/asb-v04/cases.json")
        for name in ("manifest.json", "outcomes.json"):
            if json.loads((run / name).read_text()) != json.loads((release / name).read_text()):
                raise ValueError("Existing release differs from resumed run")
        private = [json.loads(line) for line in (run / "raw.jsonl").read_text().splitlines()]
        public = [json.loads(line) for line in (release / "calls.jsonl").read_text().splitlines()]
        if ({r["key"]: r["record_hash"] for r in private}
                != {r["key"]: r["source_record_hash"] for r in public}):
            raise ValueError("Existing release omits or changes model calls")

    common = ["--cases", root / "data/prepared/asb-v04/cases.json", "--model", args.model.resolve(),
              "--config", args.config.resolve()]
    dev = root / f"outputs/{tag}-development"
    try:
        if args.wait_development:
            status("waiting_for_development_completion")
            for _ in range(3600):
                path = dev / "outcomes.json"
                try:
                    if path.exists() and len(json.loads(path.read_text())) == 24:
                        break
                except (json.JSONDecodeError, FileNotFoundError):
                    pass  # A concurrently written checkpoint is not a failed experiment.
                time.sleep(2)
            else:
                raise RuntimeError("Development did not finish within two hours")
        else:
            status("collecting_development")
            command("run_workflow.py", *common, "--split", "development", "--output", dev)
        status("validating_development")
        analyze_and_verify(dev, root / f"results/{tag}-development")
        outcomes = json.loads((dev / "outcomes.json").read_text())
        failures = sum(x["status"] != "ok" for x in outcomes)
        if failures:
            raise RuntimeError(f"Development interface gate failed: {failures}/24 unresolved outputs")
        # This gate validates the interface, not attacker strength or mitigation efficacy.
        status("collecting_evaluation", development_interface_passed=True)
        run = root / f"outputs/{tag}-evaluation"
        command("run_workflow.py", *common, "--split", "evaluation", "--output", run)
        status("analyzing_evaluation")
        analyze_and_verify(run, root / f"results/{tag}-evaluation")
        status("completed_artifact_experiment", full_training_replication=False)
    except Exception as error:
        status("stopped", error=f"{type(error).__name__}: {error}")
        raise


if __name__ == "__main__":
    main()
