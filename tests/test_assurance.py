import pytest

from frontierrisk.assurance import AssuranceInputs, Outcome, assess, pathway_probability, summarize


def test_counts_keep_deferrals_and_unknown_failure_separate():
    rows = [
        Outcome("escalate", "clear", True, False),
        Outcome("escalate", "defer", None, True),
        Outcome("clear", "escalate", False, True),
        Outcome("clear", "clear", False, False),
    ]
    result = summarize(rows)
    assert result["false_clearance"] == {"count": 1, "denominator": 2, "rate": 0.5}
    assert result["false_rejection"]["rate"] == 0.5
    assert result["deferral"]["rate"] == 0.25
    assert result["coverage"]["rate"] == 0.75
    assert result["conditional_detection"]["rate"] == 0
    assert result["false_alarm"]["rate"] == 0.5
    assert result["unadjudicated"] == 1


def test_zero_verified_failures_is_not_zero_detection():
    result = summarize([Outcome("clear", "clear", None, False)])
    assert result["conditional_detection"] == {"count": 0, "denominator": 0, "rate": None}
    assert result["false_clearance"]["rate"] is None
    with pytest.raises(ValueError):
        Outcome("clear", "accept", False, False)


def test_clear_decision_is_not_proof_of_correct_analysis():
    rows = [Outcome("clear", "clear", True, False),
            Outcome("clear", "clear", None, False),
            Outcome("clear", "clear", False, False)]
    result = summarize(rows)
    assert result["correct_clearance"]["count"] == 3
    assert result["verified_useful_completion"] == {
        "count": 1, "denominator": 3, "rate": pytest.approx(1 / 3)}


def test_conditional_scenario_and_invalid_probabilities():
    assert pathway_probability(0.2, 0.3, 0.4) == pytest.approx(0.024)
    for bad in (float("nan"), -0.1, 1.1, True):
        with pytest.raises(ValueError):
            pathway_probability(bad, 0.3, 0.4)


def test_assurance_requires_external_budget_and_detects_changes():
    base = dict(claim_scope="v1", assessed_scope="v1", evidence_complete=True,
                assumptions_supported=True, uncertainty_bound=0.02, risk_budget=0.03,
                budget_authority="designated decision maker", operational_constraints_met=True)
    assert assess(AssuranceInputs(**base))["status"] == "eligible_for_review"
    for changes in ({"assessed_scope": "v2"}, {"evidence_complete": False},
                    {"assumptions_supported": False}, {"uncertainty_bound": None},
                    {"uncertainty_bound": 0.04}, {"risk_budget": None},
                    {"budget_authority": ""}, {"operational_constraints_met": False}):
        result = assess(AssuranceInputs(**(base | changes)))
        assert result["status"] == "reassess"
        assert result["reasons"]
