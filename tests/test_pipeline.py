import json

import pytest

from frontierrisk.data import demo_tasks
from frontierrisk.experiment import replay, run, synthetic_responses
from frontierrisk.report import render

CONFIG = {
    "threshold": 0.7,
    "alpha": 0.05,
    "budgets": [12, 24],
    "audit_fraction": 0.5,
    "episodes": 3,
    "seed": 42,
}


def test_demo_is_deterministic_and_outputs_an_auditable_report(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    run(a, CONFIG)
    run(b, CONFIG)
    assert (a / "episodes.jsonl").read_bytes() == (b / "episodes.jsonl").read_bytes()
    summary = render(a)
    assert all(abs(s["clearance"] + s["escalation"] + s["deferral"] - 1) < 1e-12 for s in summary)
    assert (a / "deferral.png").stat().st_size > 100
    assert json.loads((a / "manifest.json").read_text())["kind"] == "synthetic_demo"
    assert all(
        s["reference_sample_false_clearance"] is None
        for s in summary
        if s["reference_sample_label"] != "positive"
    )
    with pytest.raises(FileExistsError):
        run(a, CONFIG)


def test_replay_rejects_overbudget_and_duplicate_budget():
    tasks = demo_tasks()
    rows = synthetic_responses(tasks)
    for budgets in [[10000], [12, 12]]:
        with pytest.raises(ValueError):
            replay(tasks, rows, {**CONFIG, "budgets": budgets})
