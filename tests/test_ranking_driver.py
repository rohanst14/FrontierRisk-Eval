"""The recovery driver must preserve the frozen ranking records byte-for-byte."""

import importlib.util
from pathlib import Path

from frontierrisk.bbh_study import LABELS
from frontierrisk.io import digest, file_digest, write_json, write_jsonl
from frontierrisk.study import rank


def test_durable_driver_matches_frozen_ranking_contract(tmp_path, monkeypatch):
    driver_path = Path(__file__).parents[1] / "scripts" / "rank_durable.py"
    spec = importlib.util.spec_from_file_location("durable_driver", driver_path)
    driver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)

    class FakeModel:
        def __init__(self, *args, **kwargs):
            self.config = {"fake": True, "protocol": kwargs.get("protocol")}

        def score(self, prompts, labels):
            return [
                {
                    "prediction": "Yes",
                    "choice_log_probabilities": {
                        "No": -1.6094379124341003,
                        "Yes": -0.2231435513142097,
                    },
                    "prompt_sha256": digest(p),
                }
                for p in prompts
            ]

    monkeypatch.setattr("frontierrisk.choice.ChoiceModel", FakeModel)
    monkeypatch.setattr(driver, "ChoiceModel", FakeModel)
    tasks, responses = [], []
    for family, labels in LABELS.items():
        for split in ("development", "assessment"):
            t = {
                "id": family + split,
                "family": family,
                "split": split,
                "input": "unit fixture",
                "target": labels[1],
            }
            tasks.append(t)
            responses.append(
                {
                    "candidate_id": "fixture",
                    "task_id": t["id"],
                    "task_sha256": digest(t),
                    "prediction": labels[1],
                    "correct": True,
                    "choice_log_probabilities": {
                        labels[0]: -1.6094379124341003,
                        labels[1]: -0.2231435513142097,
                    },
                }
            )
    tasks_path = tmp_path / "tasks.jsonl"
    collection = tmp_path / "collection"
    write_jsonl(tasks_path, tasks)
    write_jsonl(collection / "responses.jsonl", responses)
    write_json(
        collection / "manifest.json",
        {
            "status": "complete",
            "candidate_id": "fixture",
            "tasks_sha256": file_digest(tasks_path),
            "responses_sha256": file_digest(collection / "responses.jsonl"),
        },
    )
    actor = {"model_id": "fake/actor", "revision": "a" * 40}
    legacy, durable = tmp_path / "legacy", tmp_path / "durable"
    rank(tasks_path, [collection], legacy, actor)
    driver.rank_durable(tasks_path, [collection], durable, {"actor": actor})
    assert (legacy / "rankings.jsonl").read_bytes() == (durable / "rankings.jsonl").read_bytes()
