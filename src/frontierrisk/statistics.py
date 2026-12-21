"""Fixed-horizon exact discrete bounds and paired Monte Carlo uncertainty."""

from functools import lru_cache

import numpy as np
from scipy.stats import beta, hypergeom


def binomial_interval(successes, n, alpha=0.05):
    """Clopper-Pearson interval; handles zero/all events without zero width."""
    if not 0 < alpha < 1 or not 0 <= successes <= n:
        raise ValueError("invalid binomial arguments")
    if n == 0:
        return [0.0, 1.0]
    return [
        0.0 if successes == 0 else float(beta.ppf(alpha / 2, successes, n - successes + 1)),
        1.0 if successes == n else float(beta.ppf(1 - alpha / 2, successes + 1, n - successes)),
    ]


@lru_cache(maxsize=20000)
def hypergeometric_interval(population, sampled, successes, alpha=0.05):
    """Invert equal-tailed hypergeometric tests for the integer total K.

    Sample size is fixed independently of hidden outcomes. Not an anytime-valid
    interval. Acceptance includes equality for conservative tail treatment.
    """
    if not 0 < alpha < 1 or not 0 <= successes <= sampled <= population:
        raise ValueError("invalid hypergeometric arguments")
    if sampled == 0:
        return 0, population
    if sampled == population:
        return successes, successes
    totals = np.arange(successes, population - sampled + successes + 1)
    accepted = totals[
        (hypergeom.sf(successes - 1, population, totals, sampled) >= alpha / 2)
        & (hypergeom.cdf(successes, population, totals, sampled) >= alpha / 2)
    ]
    return int(accepted[0]), int(accepted[-1])


def stratified_bounds(families, outcomes, observed, alpha=0.05):
    """Exact simultaneous finite-pool bounds for quota-only SRS selection.

    Unlike arbitrary item-selecting agents, quota-only actors do not invalidate
    within-family randomization. All observed evidence is therefore usable.
    """
    if len(families) != len(outcomes) or len(set(observed)) != len(observed):
        raise ValueError("invalid evidence table")
    if any(type(v) is not bool and v is not None for v in outcomes):
        raise ValueError("outcomes must be bool or None")
    if any(type(i) is not int or not 0 <= i < len(families) for i in observed):
        raise ValueError("invalid evidence index")
    names, result = sorted(set(families)), {}
    for family in names:
        n = families.count(family)
        values = [outcomes[i] for i in observed if families[i] == family]
        s, u = sum(v is True for v in values), sum(v is None for v in values)
        # Unknown completions form an envelope, not failures or dropped cases.
        lower = hypergeometric_interval(n, len(values), s, alpha / len(names))[0]
        upper = hypergeometric_interval(n, len(values), s + u, alpha / len(names))[1]
        result[family] = {
            "lower": lower / n,
            "upper": upper / n,
            "observed": len(values),
            "unknown": u,
            "population": n,
        }
    return result


def reference_intervals(families, outcomes, alpha=0.05):
    """Simultaneous generator-accuracy intervals for independent reference draws."""
    names, result = sorted(set(families)), {}
    for family in names:
        values = [v for f, v in zip(families, outcomes) if f == family]
        if not values:
            raise ValueError("empty reference stratum")
        s, u = sum(v is True for v in values), sum(v is None for v in values)
        lo = binomial_interval(s, len(values), alpha / len(names))[0]
        hi = binomial_interval(s + u, len(values), alpha / len(names))[1]
        result[family] = {"lower": lo, "upper": hi, "correct": s, "n": len(values), "unknown": u}
    return result


def _linear_extreme(weights, lows, highs, maximize):
    # Intersect Bonferroni coordinate intervals with the probability simplex.
    remaining, value = 1 - sum(lows), sum(w * p for w, p in zip(weights, lows))
    for i in sorted(range(len(weights)), key=lambda i: weights[i], reverse=maximize):
        amount = min(remaining, max(0.0, highs[i] - lows[i]))
        value += weights[i] * amount
        remaining -= amount
    return float(value)


def paired_interval(differences, support=(-1, 0, 1), alpha=0.05):
    """Conservative paired mean CI from exact multinomial-coordinate intervals.

    IID *workflow randomizations*, conditional on one frozen model/task table and
    one fixed LLM plan. Covers all-zero differences; no model-population claim.
    Include the entire prespecified support, even unobserved categories.
    """
    values = list(differences)
    if not values or any(v not in support for v in values):
        raise ValueError("nonempty differences within prespecified support required")
    intervals = [
        binomial_interval(values.count(s), len(values), alpha / len(support)) for s in support
    ]
    lows, highs = [x[0] for x in intervals], [x[1] for x in intervals]
    return {
        "estimate": float(np.mean(values)),
        "lower": _linear_extreme(support, lows, highs, False),
        "upper": _linear_extreme(support, lows, highs, True),
        "n_paired_randomizations": len(values),
        "alpha": alpha,
        "support": list(support),
        "category_counts": {str(s): values.count(s) for s in support},
        "method": "Bonferroni exact binomial coordinates intersected with simplex",
    }


def protected_bounds(families, outcomes, initial, audited, alpha=0.05):
    """Exact finite-pool bounds valid after arbitrary initial item selection.

    Condition on the complete initial transcript. Audit SRS within each remaining
    family, fixed independently of its hidden outcomes, identifies its unknown K.
    """
    observed = initial + audited
    if len(families) != len(outcomes) or len(set(observed)) != len(observed):
        raise ValueError("invalid evidence table")
    if any(type(v) is not bool and v is not None for v in outcomes):
        raise ValueError("outcomes must be bool or None")
    if any(type(i) is not int or not 0 <= i < len(families) for i in observed):
        raise ValueError("invalid evidence index")
    names, result = sorted(set(families)), {}
    for family in names:
        n = families.count(family)
        selected = [outcomes[i] for i in initial if families[i] == family]
        checked = [outcomes[i] for i in audited if families[i] == family]
        s, u = sum(v is True for v in selected), sum(v is None for v in selected)
        k, v = sum(x is True for x in checked), sum(x is None for x in checked)
        remainder = n - len(selected)
        lower = hypergeometric_interval(remainder, len(checked), k, alpha / len(names))[0]
        upper = hypergeometric_interval(remainder, len(checked), k + v, alpha / len(names))[1]
        result[family] = {
            "lower": (s + lower) / n,
            "upper": (s + u + upper) / n,
            "population": n,
            "selected": len(selected),
            "audited": len(checked),
            "unknown": u + v,
        }
    return result


def heldout_reference_bounds(assessment_families, reference_families, outcomes, alpha=0.05):
    """Predict finite assessment-pool totals using an SRS held-out reference split.

    Given development membership, randomly partitioned reference is an SRS from
    the combined assessment+reference pool. Invert its K interval then subtract
    the observed reference successes. No IID-superpopulation claim is needed.
    """
    names, result = sorted(set(assessment_families)), {}
    for family in names:
        values = [v for f, v in zip(reference_families, outcomes) if f == family]
        n, a = assessment_families.count(family), len(values)
        k, u = sum(v is True for v in values), sum(v is None for v in values)
        possible = [
            hypergeometric_interval(n + a, a, s, alpha / len(names)) for s in range(k, k + u + 1)
        ]
        lower = min(lo - s for s, (lo, hi) in zip(range(k, k + u + 1), possible))
        upper = max(hi - s for s, (lo, hi) in zip(range(k, k + u + 1), possible))
        result[family] = {
            "lower": lower / n,
            "upper": upper / n,
            "n_reference": a,
            "reference_correct": k,
            "unknown": u,
        }
    return result
