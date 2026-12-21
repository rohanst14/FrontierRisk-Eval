import itertools

import numpy as np
import pytest

from frontierrisk.audit import (
    acquire,
    decide,
    population_bounds,
    reference_label,
    validate_quota,
)


def test_protected_audit_is_disjoint_and_budget_matched():
    families = ["a"] * 12 + ["b"] * 12
    for selector, audit in itertools.product(["uniform", "stratified"],
                                              ["none", "random", "stratified"]):
        selected, checked = acquire(families, 16, selector, audit, .5, 42)
        assert len(selected) + len(checked) == 16
        assert len(set(selected + checked)) == 16


def test_full_pool_is_exact_and_selection_invariant():
    families, outcomes = ["a"] * 5 + ["b"] * 5, [True] * 3 + [False] * 7
    for selector, audit in itertools.product(["uniform", "stratified"],
                                              ["none", "random", "stratified"]):
        selected, checked = acquire(families, 10, selector, audit, .5, 42)
        bounds = population_bounds(families, outcomes, selected, checked)
        assert bounds["a"]["lower"] == bounds["a"]["upper"] == .6
        assert bounds["b"]["lower"] == bounds["b"]["upper"] == 0


def test_missing_family_cannot_be_cleared():
    bounds = population_bounds(["a", "b"], [False, True], [0], [])
    assert bounds["b"]["lower"] == 0 and bounds["b"]["upper"] == 1
    assert decide(bounds, .7) == "defer"


def test_unknown_is_not_silently_a_failure():
    bounds = population_bounds(["a"] * 3, [False, None, None], [0, 1, 2], [])
    assert bounds["a"]["upper"] == 2 / 3
    assert decide(bounds, .5) == "defer"
    assert reference_label(["a"], [None], .7) == "uncertain"


def test_corrected_estimator_is_design_unbiased_by_exhaustive_enumeration():
    # Deliberately biased initial evidence: all selected outcomes are zero.
    outcomes = [False, False, True, True, True, False]
    estimates = [population_bounds(["a"] * 6, outcomes, [0, 1], list(a))["a"]["estimate"]
                 for a in itertools.combinations(range(2, 6), 2)]
    assert np.mean(estimates) == pytest.approx(.5)
    assert np.mean(outcomes[:2]) == 0  # Naive selected-only mean is biased.


@pytest.mark.parametrize("quotas", [{"a": True}, {"a": -1}, {"a": 3}, {"a": 1, "b": 0}])
def test_invalid_allocations_rejected(quotas):
    with pytest.raises(ValueError):
        validate_quota(quotas, {"a": 2}, 1)


def test_duplicate_evidence_rejected():
    with pytest.raises(ValueError, match="overlap"):
        population_bounds(["a"], [True], [0], [0])


def test_oversized_budget_rejected():
    with pytest.raises(ValueError):
        acquire(["a"], 2, "uniform", "none", .5, 42)
