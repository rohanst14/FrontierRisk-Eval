"""Local Hugging Face inference; immutable revisions and no remote model code."""

import time

from .io import digest, environment, file_digest, read_jsonl, write_json, write_jsonl
from .scoring import PARSER_VERSION, extract_answer, score, task_prompt

SMOKE_MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
SMOKE_REVISION = "12fd25f77366fa6b3b4b768ec3050bf629380bac"


class LocalModel:
    def __init__(self, model_id, revision, device="cpu", max_new_tokens=64):
        import re

        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        if not re.fullmatch(r"[a-f0-9]{40}", revision):
            raise ValueError("model revision must be an immutable 40-character commit SHA")
        if device != "cpu" and not device.startswith("cuda"):
            raise ValueError("device must be cpu or cuda[:index]")
        if max_new_tokens < 1:
            raise ValueError("max_new_tokens must be positive")
        torch.set_num_threads(min(4, torch.get_num_threads()))
        self.torch, self.model_id, self.revision = torch, model_id, revision
        self.limit, self.device = max_new_tokens, device
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_id, revision=revision, trust_remote_code=False
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            revision=revision,
            trust_remote_code=False,
            use_safetensors=True,
            dtype=torch.float32 if device == "cpu" else torch.bfloat16,
        ).to(device)
        self.model.eval()

    def generate(self, prompt):
        inputs = self.tokenizer.apply_chat_template(
            [{"role": "user", "content": prompt}],
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
            return_dict=True,
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        start = time.perf_counter()
        with self.torch.inference_mode():
            output = self.model.generate(
                **inputs,
                max_new_tokens=self.limit,
                do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        generated = output[0, inputs["input_ids"].shape[-1] :]
        eos = self.model.generation_config.eos_token_id
        eos = [eos] if isinstance(eos, int) else (eos or [])
        truncated = len(generated) >= self.limit and int(generated[-1]) not in eos
        return {
            "text": self.tokenizer.decode(generated, skip_special_tokens=True),
            "input_tokens": int(inputs["input_ids"].shape[-1]),
            "output_tokens": len(generated),
            "seconds": time.perf_counter() - start,
            "truncated": truncated,
        }


def collect(
    tasks_path, output, model_id, revision, device="cpu", max_new_tokens=64, limit_per_split=None
):
    from pathlib import Path

    output = Path(output)
    if output.exists():
        raise FileExistsError("refusing to overwrite response records; use a fresh path")
    tasks = read_jsonl(tasks_path)
    if not tasks or len({t["id"] for t in tasks}) != len(tasks):
        raise ValueError("nonempty uniquely identified tasks required")
    for task in tasks:
        if extract_answer(task["target"], task["family"]) is None:
            raise ValueError("gold answer cannot be parsed; fix the scorer before inference")
    if limit_per_split is not None:
        if limit_per_split < 1:
            raise ValueError("limit_per_split must be positive")
        counts, chosen = {}, []
        for task in tasks:
            key = task["family"], task["split"]
            counts[key] = counts.get(key, 0) + 1
            if counts[key] <= limit_per_split:
                chosen.append(task)
        tasks = chosen
    provenance = environment()
    model = LocalModel(model_id, revision, device, max_new_tokens)
    configuration = {
        "model_id": model_id,
        "revision": revision,
        "device": device,
        "do_sample": False,
        "max_new_tokens": max_new_tokens,
        "prompt_version": "task_prompt-v1",
        "parser_version": PARSER_VERSION,
    }
    candidate_id = f"{model_id}@{revision[:12]}#{digest(configuration)[:12]}"
    rows = []
    for index, task in enumerate(tasks):
        prompt = task_prompt(task)  # Target never enters the model prompt.
        try:
            generation = model.generate(prompt)
            result = score(
                generation["text"], task["target"], task["family"], generation["truncated"]
            )
        except (RuntimeError, ValueError) as error:
            generation = {"text": "", "error_type": type(error).__name__}
            result = {"prediction": None, "correct": None, "status": "generation_error"}
        rows.append(
            {
                "candidate_id": candidate_id,
                "task_id": task["id"],
                "family": task["family"],
                "split": task["split"],
                "task_sha256": digest(task),
                "prompt_sha256": digest(prompt),
                "generation": generation,
                **result,
            }
        )
        if (index + 1) % 10 == 0:
            print(f"collected {index + 1}/{len(tasks)}", flush=True)
    write_jsonl(output, rows)
    write_jsonl(output.with_suffix(".tasks.jsonl"), tasks)
    write_json(
        output.with_suffix(".manifest.json"),
        {
            "kind": "model_inference_smoke" if limit_per_split else "model_inference",
            "model_id": model_id,
            "model_revision": revision,
            "candidate_id": candidate_id,
            "configuration": configuration,
            "device": device,
            "generation": {"do_sample": False, "max_new_tokens": max_new_tokens},
            "limit_per_family_split": limit_per_split,
            "parser_version": PARSER_VERSION,
            "tasks_sha256": file_digest(tasks_path),
            "responses_sha256": file_digest(output),
            "scoped_tasks_sha256": file_digest(output.with_suffix(".tasks.jsonl")),
            "environment": provenance,
            "n_records": len(rows),
        },
    )
    return rows
