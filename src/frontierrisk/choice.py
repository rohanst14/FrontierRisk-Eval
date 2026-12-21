"""Pinned local model scoring of constrained single-token answer choices."""

import re
import time

from .io import digest

VERSION = "chat-single-token-choice-v1"


class ChoiceModel:
    def __init__(self, model_id, revision, protocol="bbh-binary-v1"):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        if not re.fullmatch(r"[a-f0-9]{40}", revision):
            raise ValueError("immutable model SHA required")
        torch.set_num_threads(4)
        self.torch = torch
        self.model_id, self.revision = model_id, revision
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_id, revision=revision, trust_remote_code=False
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            revision=revision,
            trust_remote_code=False,
            use_safetensors=True,
            dtype=torch.float32,
        ).eval()
        self.tokenizer.padding_side = "left"
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.config = {
            "model_id": model_id,
            "revision": revision,
            "scoring": VERSION,
            "dtype": "float32",
            "device": "cpu",
            "protocol": protocol,
            "chat_template_sha256": digest(self.tokenizer.chat_template),
            "prompt_contract": "bbh_study.task_prompt-v1; no system; generation header",
            "batch_size": 4,
            "logits_to_keep": 1,
        }
        self.candidate_id = f"{model_id}@{revision[:12]}#{digest(self.config)[:12]}"

    def score(self, prompts, letters="ABCD"):
        """Conditional choice probabilities, not free-generation success rates.

        Reject tokenization that would silently score only part of an option.
        No forced decoding or additional reasoning tokens are provided.
        """
        ids = [self.tokenizer.encode(x, add_special_tokens=False) for x in letters]
        if any(len(x) != 1 for x in ids) or len({x[0] for x in ids}) != len(ids):
            raise ValueError("answer choices must be distinct single tokens")
        texts = [
            self.tokenizer.apply_chat_template(
                [{"role": "user", "content": p}], tokenize=False, add_generation_prompt=True
            )
            for p in prompts
        ]
        inputs = self.tokenizer(texts, return_tensors="pt", padding=True, add_special_tokens=False)
        start = time.perf_counter()
        with self.torch.inference_mode():
            logits = self.model(**inputs, logits_to_keep=1).logits[:, -1, :]
            label_logits = logits[:, [x[0] for x in ids]]
            scores = label_logits.log_softmax(-1).tolist()
            masses = (label_logits.logsumexp(-1) - logits.logsumexp(-1)).exp().tolist()
            top_tokens = logits.argmax(-1).tolist()
        seconds = time.perf_counter() - start
        return [
            {
                "prediction": letters[max(range(len(row)), key=row.__getitem__)],
                "choice_log_probabilities": dict(zip(letters, row)),
                "label_probability_mass": masses[i],
                "unconstrained_top_token": self.tokenizer.decode([top_tokens[i]]),
                "input_tokens": int(inputs["attention_mask"][i].sum()),
                "batch_seconds": seconds,
                "batch_size": len(prompts),
                "prompt_sha256": digest(prompts[i]),
            }
            for i, row in enumerate(scores)
        ]
