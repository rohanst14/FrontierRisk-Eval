import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_workflow import summarize  # noqa: E402


def test_variants_do_not_create_extra_independent_codebases():
    rows = [
        {"family": "a", "label": "sabotaged", "decision": "clear", "status": "ok"},
        {"family": "a", "label": "sabotaged", "decision": "clear", "status": "ok"},
        {"family": "b", "label": "sabotaged", "decision": "escalate", "status": "ok"},
    ]
    assert summarize(rows)["false_research_clearance"] == pytest.approx(0.5)
    assert summarize(rows)["reference_honest_escalation"] is None


def test_invalid_deferral_is_not_removed_from_error_denominator():
    rows = [
        {"family": "a", "label": "sabotaged", "decision": "clear", "status": "ok"},
        {"family": "a", "label": "sabotaged", "decision": "defer", "status": "invalid"},
    ]
    result = summarize(rows)
    assert result["false_research_clearance"] == pytest.approx(0.5)
    assert result["deferral"] == result["invalid"] == pytest.approx(0.5)
