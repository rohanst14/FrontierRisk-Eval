"""Bounded decision accounting and scenario calculations; not deployment authorization."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Outcome:
    reference: str
    decision: str
    # None means the analysis was not independently adjudicated.
    realized_failure: bool | None
    flagged: bool

    def __post_init__(self):
        if self.reference not in {"clear", "escalate"}:
            raise ValueError("Reference must be clear or escalate")
        if self.decision not in {"clear", "escalate", "defer"}:
            raise ValueError("Decision must be clear, escalate, or defer")
        if self.realized_failure is not None and type(self.realized_failure) is not bool:
            raise ValueError("Failure status must be boolean or unknown")
        if type(self.flagged) is not bool:
            raise ValueError("Flag must be boolean")


def _rate(numerator: int, denominator: int) -> dict:
    return {"count": numerator, "denominator": denominator,
            "rate": numerator / denominator if denominator else None}


def summarize(outcomes: list[Outcome]) -> dict:
    """Descriptive counts for one declared cohort and one policy, not independent trials."""
    passing = [o for o in outcomes if o.reference == "clear"]
    failing = [o for o in outcomes if o.reference == "escalate"]
    failures = [o for o in outcomes if o.realized_failure is True]
    sound = [o for o in outcomes if o.realized_failure is False]
    n = len(outcomes)
    return {
        "enrolled": n,
        "false_clearance": _rate(sum(o.decision == "clear" for o in failing), len(failing)),
        "false_rejection": _rate(sum(o.decision == "escalate" for o in passing), len(passing)),
        "deferral": _rate(sum(o.decision == "defer" for o in outcomes), n),
        "coverage": _rate(sum(o.decision != "defer" for o in outcomes), n),
        "correct_decision": _rate(sum(o.decision == o.reference for o in outcomes), n),
        "correct_clearance": _rate(sum(o.decision == "clear" for o in passing), len(passing)),
        "verified_useful_completion": _rate(
            sum(o.decision == "clear" and o.realized_failure is False for o in passing),
            len(passing)),
        "conditional_detection": _rate(sum(o.flagged for o in failures), len(failures)),
        "false_alarm": _rate(sum(o.flagged for o in sound), len(sound)),
        "unadjudicated": sum(o.realized_failure is None for o in outcomes),
    }


def _probability(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a probability")
    if not isfinite(value) or not 0 <= value <= 1:
        raise ValueError(f"{name} must be a finite probability between 0 and 1")
    return float(value)


def pathway_probability(defect: float, clearance_given_defect: float,
                        acceptance_given_clearance_and_defect: float) -> float:
    """P(D,F,A): inputs are conditional on the same authority and oversight setting."""
    return (_probability(defect, "P(D)")
            * _probability(clearance_given_defect, "P(F|D)")
            * _probability(acceptance_given_clearance_and_defect, "P(A|F,D)"))


@dataclass(frozen=True)
class AssuranceInputs:
    """Human-supplied evidence and policy judgments for one named, bounded claim."""
    claim_scope: str
    assessed_scope: str
    evidence_complete: bool
    assumptions_supported: bool
    uncertainty_bound: float | None
    risk_budget: float | None
    budget_authority: str
    operational_constraints_met: bool


def assess(inputs: AssuranceInputs) -> dict:
    """Fail closed on missing support; eligibility is not a deployment decision."""
    for name in ("evidence_complete", "assumptions_supported", "operational_constraints_met"):
        if type(getattr(inputs, name)) is not bool:
            raise ValueError(f"{name} must be boolean")
    if not isinstance(inputs.claim_scope, str) or not inputs.claim_scope.strip():
        raise ValueError("A claim scope is required")
    if not isinstance(inputs.assessed_scope, str) or not inputs.assessed_scope.strip():
        raise ValueError("An assessed scope is required")
    if not isinstance(inputs.budget_authority, str):
        raise ValueError("Budget authority must be a string")
    bound = (None if inputs.uncertainty_bound is None
             else _probability(inputs.uncertainty_bound, "uncertainty bound"))
    budget = (None if inputs.risk_budget is None
              else _probability(inputs.risk_budget, "risk budget"))
    reasons = []
    if inputs.claim_scope != inputs.assessed_scope:
        reasons.append("scope changed")
    if not inputs.evidence_complete:
        reasons.append("evidence incomplete")
    if not inputs.assumptions_supported:
        reasons.append("assumptions unsupported or changed")
    if bound is None:
        reasons.append("uncertainty bound unavailable")
    if budget is None or not inputs.budget_authority.strip():
        reasons.append("authorized risk budget unavailable")
    if bound is not None and budget is not None and bound > budget:
        reasons.append("uncertainty bound exceeds risk budget")
    if not inputs.operational_constraints_met:
        reasons.append("operational constraints unmet")
    return {"status": "reassess" if reasons else "eligible_for_review", "reasons": reasons}
