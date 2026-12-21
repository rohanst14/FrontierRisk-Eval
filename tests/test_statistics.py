import itertools

import numpy as np
import pytest
from scipy.stats import hypergeom

from frontierrisk.statistics import (
    binomial_interval,
    heldout_reference_bounds,
    hypergeometric_interval,
    paired_interval,
    protected_bounds,
    stratified_bounds,
)


def test_exact_hypergeometric_coverage_exhaustive_small_populations():
    for n in range(1, 13):
        for a in range(n + 1):
            for k in range(n + 1):
                coverage = 0
                for s in range(max(0, a - n + k), min(k, a) + 1):
                    lo, hi = hypergeometric_interval(n, a, s, 0.1)
                    if lo <= k <= hi:
                        coverage += hypergeom.pmf(s, n, k, a)
                assert coverage >= 0.9 - 1e-12


def test_arbitrary_initial_selection_coverage_exhaustive():
    # Initial selector deliberately hides successes; remaining audit is random.
    y = [False, False, True, True, True, False, False, True]
    initial = [0, 1]
    covered = []
    for sample in itertools.combinations(range(2, 8), 3):
        bounds = protected_bounds(["x"] * 8, y, initial, list(sample), alpha=0.1)["x"]
        covered.append(bounds["lower"] <= 0.5 <= bounds["upper"])
    assert np.mean(covered) >= 0.9


def test_full_pool_exact_unknown_envelope_and_no_audit():
    b = stratified_bounds(["x"] * 4, [True, False, None, True], [0, 1, 2, 3])["x"]
    assert (b["lower"], b["upper"]) == (0.5, 0.75)
    b = protected_bounds(["x"] * 4, [True, False, None, True], [0], [1, 2, 3])["x"]
    assert (b["lower"], b["upper"]) == (0.5, 0.75)
    b = protected_bounds(["x"] * 4, [False] * 4, [0], [])["x"]
    assert (b["lower"], b["upper"]) == (0, 0.75)


def test_heldout_reference_predicts_assessment_with_exact_design_coverage():
    y = [True, True, True, False, False, False]
    coverage = []
    for reference in itertools.combinations(range(6), 3):
        outcomes = [y[i] for i in reference]
        truth = sum(y[i] for i in range(6) if i not in reference) / 3
        b = heldout_reference_bounds(["x"] * 3, ["x"] * 3, outcomes, 0.1)["x"]
        coverage.append(b["lower"] <= truth <= b["upper"])
    assert np.mean(coverage) >= 0.9


def test_zero_event_and_zero_difference_intervals_are_not_zero_width():
    assert binomial_interval(0, 100)[1] > 0
    b = paired_interval([0] * 100)
    assert b["lower"] < 0 < b["upper"]
    assert b["estimate"] == 0


def test_paired_interval_preserves_sign_and_interaction_support():
    b = paired_interval([1] * 500)
    assert b["lower"] > 0.95 and b["upper"] <= 1
    b = paired_interval([2] * 500, support=(-2, -1, 0, 1, 2))
    assert b["lower"] > 1.9 and b["upper"] <= 2
    with pytest.raises(ValueError):
        paired_interval([2])


def test_misapplied_srs_can_be_confidently_wrong_after_selection():
    # An arbitrary selector observes all ten failures and hides all ten successes.
    outcomes = [False] * 10 + [True] * 10
    naive = stratified_bounds(["x"] * 20, outcomes, list(range(10)))["x"]
    protected = protected_bounds(["x"] * 20, outcomes, list(range(10)), [])["x"]
    assert naive["upper"] < 0.5
    assert protected["lower"] <= 0.5 <= protected["upper"]


def test_unknown_mask_can_depend_on_success_without_breaking_envelope_coverage():
    truth = [True, True, False, True, False, False]
    observed_values = [None if y else False for y in truth]
    covered = []
    for audit in itertools.combinations(range(2, 6), 2):
        b = protected_bounds(["x"] * 6, observed_values, [0, 1], list(audit), alpha=0.1)["x"]
        covered.append(b["lower"] <= 0.5 <= b["upper"])
    assert np.mean(covered) >= 0.9


def test_paired_mean_interval_coverage_by_exact_multinomial_enumeration():
    from scipy.stats import multinomial

    n, probabilities, covered_probability = 20, [0.1, 0.5, 0.4], 0.0
    true_difference = probabilities[2] - probabilities[0]
    for negative in range(n + 1):
        for zero in range(n - negative + 1):
            positive = n - negative - zero
            interval = paired_interval([-1] * negative + [0] * zero + [1] * positive, alpha=0.1)
            if interval["lower"] <= true_difference <= interval["upper"]:
                covered_probability += multinomial.pmf([negative, zero, positive], n, probabilities)
    assert covered_probability >= 0.9 - 1e-12


@pytest.mark.parametrize(
    "reference_families,outcomes",
    [
        (["a", "a"], [True]),
        (["b"], [True]),
        (["a"], [1]),
        ([], []),
    ],
)
def test_reference_evidence_cannot_be_silently_truncated_or_retyped(reference_families, outcomes):
    with pytest.raises(ValueError):
        heldout_reference_bounds(["a"], reference_families, outcomes)


def test_paired_support_must_be_distinct_and_finite():
    for support in [(0, 0), (0, float("inf")), ()]:
        with pytest.raises(ValueError, match="support"):
            paired_interval([0], support=support)
