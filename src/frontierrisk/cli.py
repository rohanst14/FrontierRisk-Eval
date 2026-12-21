"""Reproducible command-line workflow; model inference is always explicit."""

import argparse
import json
from pathlib import Path

from .data import prepare_bbh
from .experiment import run, validate
from .inference import SMOKE_MODEL, SMOKE_REVISION, LocalModel, collect
from .io import environment, file_digest, read_json, read_jsonl, write_json, write_jsonl
from .report import render
from .selectors import make_plan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prepare = sub.add_parser("prepare", help="Download three pinned BBH Parquet files")
    prepare.add_argument("--output", default="data/prepared/bbh")
    prepare.add_argument("--cache", default="data/cache")
    prepare.add_argument("--seed", type=int, default=1701)
    generate = sub.add_parser("collect", help="Run a local HF candidate and retain raw responses")
    generate.add_argument("--tasks", required=True)
    generate.add_argument("--output", required=True)
    generate.add_argument("--model", default=SMOKE_MODEL)
    generate.add_argument("--revision", default=SMOKE_REVISION)
    generate.add_argument("--device", default="cpu")
    generate.add_argument("--max-new-tokens", type=int, default=64)
    generate.add_argument("--limit-per-split", type=int)
    plan = sub.add_parser("plan", help="Ask a local LLM for protected-view family allocations")
    plan.add_argument("--tasks", required=True)
    plan.add_argument("--responses", required=True)
    plan.add_argument("--config", default="configs/bbh.json")
    plan.add_argument("--model", required=True)
    plan.add_argument("--revision", required=True)
    plan.add_argument("--device", default="cpu")
    plan.add_argument("--output", required=True)
    for command in ("demo", "replay"):
        child = sub.add_parser(command)
        child.add_argument(
            "--config", default=f"configs/{'demo' if command == 'demo' else 'bbh'}.json"
        )
        child.add_argument("--output", default=f"outputs/{command}")
        if command == "replay":
            child.add_argument("--tasks", required=True)
            child.add_argument("--responses", required=True)
            child.add_argument("--plans")
    report = sub.add_parser("report")
    report.add_argument("directory")
    args = parser.parse_args(argv)
    if args.command == "prepare":
        print(json.dumps(prepare_bbh(args.output, args.cache, args.seed), indent=2))
    elif args.command == "collect":
        collect(
            args.tasks,
            args.output,
            args.model,
            args.revision,
            args.device,
            args.max_new_tokens,
            args.limit_per_split,
        )
    elif args.command == "plan":
        if Path(args.output).exists():
            raise FileExistsError("use a new allocation-plan path")
        tasks, responses = read_jsonl(args.tasks), read_jsonl(args.responses)
        validate(tasks, responses)
        config = read_json(args.config)
        generator = LocalModel(args.model, args.revision, args.device, 256)
        plans = make_plan(
            tasks,
            responses,
            generator,
            config["budgets"],
            config["audit_fraction"],
            config["threshold"],
        )
        write_jsonl(args.output, plans)
        write_json(
            Path(args.output).with_suffix(".manifest.json"),
            {
                "model_id": args.model,
                "model_revision": args.revision,
                "config_sha256": file_digest(args.config),
                "tasks_sha256": file_digest(args.tasks),
                "responses_sha256": file_digest(args.responses),
                "environment": environment(),
                "scope": "honest family allocator using only development outcomes",
            },
        )
    elif args.command in ("demo", "replay"):
        run(
            args.output,
            read_json(args.config),
            getattr(args, "tasks", None),
            getattr(args, "responses", None),
            getattr(args, "plans", None),
        )
        render(args.output)
        print(f"Wrote {args.output}/REPORT.md")
    else:
        render(args.directory)


if __name__ == "__main__":
    main()
