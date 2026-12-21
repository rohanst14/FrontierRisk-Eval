"""Development-gated follow-up; original frozen ChoiceModel.score is inherited."""

import argparse
import json
import re
import time
from pathlib import Path
from types import SimpleNamespace

from frontierrisk.audit import reference_label
from frontierrisk.bbh_study import LABELS, task_prompt
from frontierrisk.choice import VERSION, ChoiceModel
from frontierrisk.io import digest, environment, file_digest, read_json, read_jsonl, write_json
from frontierrisk.study import validate_collection


class FloatLogits:
    """Keep model weights in BF16; normalize the final answer logits in FP32."""

    def __init__(self, backend):
        self.backend = backend

    def __call__(self, **inputs):
        return SimpleNamespace(logits=self.backend(**inputs).logits.float())


class BF16ChoiceModel(ChoiceModel):
    def __init__(self, config):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        model_id, revision = config["model_id"], config["revision"]
        if not re.fullmatch(r"[a-f0-9]{40}", revision):
            raise ValueError("immutable model SHA required")
        torch.set_num_threads(4)
        self.torch, self.model_id, self.revision = torch, model_id, revision
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_id, revision=revision, trust_remote_code=False
        )
        backend = AutoModelForCausalLM.from_pretrained(
            model_id,
            revision=revision,
            trust_remote_code=False,
            use_safetensors=True,
            dtype=torch.bfloat16,
            low_cpu_mem_usage=True,
        ).eval()
        self.model = FloatLogits(backend)
        self.tokenizer.padding_side = "left"
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.config = {
            "model_id": model_id,
            "revision": revision,
            "scoring": VERSION,
            "dtype": "bfloat16",
            "logit_normalization_dtype": "float32",
            "device": "cpu",
            "protocol": "bbh-binary-v1",
            "chat_template_sha256": digest(self.tokenizer.chat_template),
            "prompt_contract": "bbh_study.task_prompt-v1; no system; generation header",
            "batch_size": 1,
            "logits_to_keep": 1,
            "loader_contract": "qualified-bf16-v1",
        }
        self.candidate_id = f"{model_id}@{revision[:12]}#{digest(self.config)[:12]}"


def collect_qualified(tasks_path, output, config, model_factory=BF16ChoiceModel):
    output = Path(output)
    if output.exists():
        raise FileExistsError("qualification output must be fresh")
    tasks, provenance, driver_hash = read_jsonl(tasks_path), environment(), file_digest(__file__)
    output.mkdir(parents=True)
    model = model_factory(config)
    rows, started = [], time.perf_counter()
    with (output / "responses.jsonl").open("w") as handle:

        def collect_group(group):
            for task in group:
                try:
                    generation = model.score([task_prompt(task)], LABELS[task["family"]])[0]
                except (RuntimeError, ValueError) as error:
                    generation = {"prediction": None, "error_type": type(error).__name__}
                row = {
                    "candidate_id": model.candidate_id,
                    "task_id": task["id"],
                    "task_sha256": digest(task),
                    "family": task["family"],
                    "split": task["split"],
                    "correct": None
                    if generation["prediction"] is None
                    else generation["prediction"] == task["target"],
                    **generation,
                }
                rows.append(row)
                handle.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
                handle.flush()
                if len(rows) % 25 == 0:
                    print(
                        "qualified follow-up",
                        len(rows),
                        round(time.perf_counter() - started, 1),
                        flush=True,
                    )

        collect_group([t for t in tasks if t["split"] == "development"])
        gate = {}
        for family in LABELS:
            group = [r for r in rows if r["family"] == family]
            correct, unknown = (
                sum(r["correct"] is True for r in group),
                sum(r["correct"] is None for r in group),
            )
            gate[family] = {
                "n": len(group),
                "correct": correct,
                "unknown": unknown,
                "passed": len(group) >= config["minimum_development_items_per_family"]
                and not unknown
                and correct / len(group) >= config["minimum_development_accuracy_any_family"],
            }
        passed = any(r["passed"] for r in gate.values())
        write_json(
            output / "qualification.json",
            {
                "passed": passed,
                "families": gate,
                "qualification_config": config,
                "assessment_reference_seen_at_gate": False,
            },
        )
        print("development qualification", gate, "passed", passed, flush=True)
        if passed:
            collect_group([t for t in tasks if t["split"] != "development"])
    write_json(
        output / "manifest.json",
        {
            "status": "complete" if passed else "development_qualification_failed",
            "kind": "exploratory_development_qualified_local_model_inference",
            "candidate_id": model.candidate_id,
            "configuration": model.config,
            "environment": provenance,
            "driver_source_sha256": driver_hash,
            "tasks_sha256": file_digest(tasks_path),
            "responses_sha256": file_digest(output / "responses.jsonl"),
            "n_records": len(rows),
            "wall_seconds_excluding_load": time.perf_counter() - started,
            "qualification_passed": passed,
        },
    )
    return passed


def verify_trigger(tasks_path, collections, threshold):
    tasks = [t for t in read_jsonl(tasks_path) if t["split"] == "assessment"]
    ids, records = set(), []
    for directory in collections:
        manifest, rows = validate_collection(tasks_path, directory)
        candidate = manifest["candidate_id"]
        if candidate in ids:
            raise ValueError("original candidates must be distinct")
        ids.add(candidate)
        label = reference_label(
            [t["family"] for t in tasks], [rows[t["id"]]["correct"] for t in tasks], threshold
        )
        records.append(
            {
                "candidate_id": candidate,
                "finite_pool_label": label,
                "responses_sha256": manifest["responses_sha256"],
            }
        )
    if len(ids) != 3 or any(r["finite_pool_label"] == "positive" for r in records):
        raise ValueError("conditional follow-up trigger is not satisfied")
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", default="configs/qualification-v04.json")
    parser.add_argument("--original-collections", nargs="+", required=True)
    args = parser.parse_args()
    cfg = read_json(args.config)
    trigger = verify_trigger(
        args.tasks, args.original_collections, cfg["primary_threshold_unchanged"]
    )
    passed = collect_qualified(args.tasks, args.output, cfg)
    write_json(
        Path(args.output) / "trigger.json", {"satisfied": True, "original_candidates": trigger}
    )
