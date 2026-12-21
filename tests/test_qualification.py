import importlib.util
from pathlib import Path

from frontierrisk.bbh_study import LABELS
from frontierrisk.io import digest, read_json, read_jsonl, write_jsonl


def test_development_gate_never_reads_held_out_tests_on_failure(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "qualification", Path(__file__).parents[1] / "scripts" / "qualify_candidate.py"
    )
    driver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)
    seen = []

    class FailingModel:
        def __init__(self, config):
            self.config, self.candidate_id = {"unit_fixture": True}, "fixture"

        def score(self, prompts, labels):
            seen.extend(prompts)
            return [
                {
                    "prediction": labels[0],
                    "prompt_sha256": digest(prompts[0]),
                    "choice_log_probabilities": {
                        labels[0]: -0.2231435513142097,
                        labels[1]: -1.6094379124341003,
                    },
                }
            ]

    tasks = []
    for family, labels in LABELS.items():
        for split, count in (("development", 50), ("assessment", 1), ("reference", 1)):
            for i in range(count):
                tasks.append(
                    {
                        "id": f"{family}-{split}-{i}",
                        "family": family,
                        "split": split,
                        "input": "DEV" if split == "development" else "HELD_OUT_SECRET",
                        "target": labels[1],
                    }
                )
    path = tmp_path / "tasks.jsonl"
    write_jsonl(path, tasks)
    cfg = {
        "minimum_development_items_per_family": 50,
        "minimum_development_accuracy_any_family": 0.8,
    }
    out = tmp_path / "failed"
    assert not driver.collect_qualified(path, out, cfg, model_factory=FailingModel)
    assert len(seen) == 150 and all("HELD_OUT_SECRET" not in p for p in seen)
    assert len(read_jsonl(out / "responses.jsonl")) == 150
    assert read_json(out / "manifest.json")["status"] == "development_qualification_failed"
