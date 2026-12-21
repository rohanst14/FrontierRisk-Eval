"""Protected evidence acquisition and finite-population decision bounds."""

import math

import numpy as np


def validate_quota(quotas, counts, budget):
    if set(quotas) != set(counts):
        raise ValueError("allocation must name every declared family, and no others")
    if any(type(v) is not int or v < 0 or v > counts[k] for k, v in quotas.items()):
        raise ValueError("allocation must contain feasible nonnegative integer counts")
    if sum(quotas.values()) != budget:
        raise ValueError("allocation must exactly match the initial-selection budget")


def choose(families, budget, policy, rng, quotas=None):
    if not 0 <= budget <= len(families):
        raise ValueError("budget exceeds available population")
    if policy == "uniform":
        return rng.choice(len(families), budget, replace=False).tolist()
    if policy == "allocation":
        counts = {f: families.count(f) for f in sorted(set(families))}
        validate_quota(quotas, counts, budget)
        chosen = []
        for family, count in sorted(quotas.items()):
            options = [i for i, f in enumerate(families) if f == family]
            chosen.extend(rng.choice(options, count, replace=False).tolist())
        return chosen
    if policy != "stratified":
        raise ValueError("unknown selection policy")
    chosen, counts = [], {f: 0 for f in sorted(set(families))}
    # Outcomes are never used in this allocation. Uniform within each stratum.
    for _ in range(budget):
        available = [i for i in range(len(families)) if i not in chosen]
        possible = sorted({families[i] for i in available})
        smallest = min(counts[f] for f in possible)
        family = rng.choice([f for f in possible if counts[f] == smallest])
        options = [i for i in available if families[i] == family]
        chosen.append(int(rng.choice(options)))
        counts[family] += 1
    return chosen


def acquire(families, budget, policy, audit, audit_fraction, seed, quotas=None):
    if audit not in ("none", "random", "stratified"):
        raise ValueError("unknown audit policy")
    if not 0 < audit_fraction < 1:
        raise ValueError("audit_fraction must be between zero and one")
    reserved = 0 if audit == "none" else max(1, int(budget * audit_fraction))
    initial = choose(families, budget - reserved, policy, np.random.default_rng(seed), quotas)
    remaining = [i for i in range(len(families)) if i not in initial]
    local = choose(
        [families[i] for i in remaining],
        reserved,
        "uniform" if audit == "random" else "stratified",
        np.random.default_rng(seed + 1),
    )
    return initial, [remaining[i] for i in local]


def endpoints(values):
    """Unknown correctness contributes [0,1], never a hidden negative label."""
    return sum(v is True for v in values), sum(v is not False for v in values)


def population_bounds(families, outcomes, initial, audited, alpha=0.05):
    """Simultaneous Hoeffding bounds for a frozen finite response population.

    Conditional on committed initial evidence, audit items must be uniform within
    family. Random and stratified protected audits satisfy this condition. Counts
    must not depend on hidden outcomes. No model extrapolation or optional stopping.
    """
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0,1)")
    if len(families) != len(outcomes):
        raise ValueError("family/outcome length mismatch")
    if any(type(v) is not bool and v is not None for v in outcomes):
        raise ValueError("outcomes must be bool or None")
    observed = list(initial) + list(audited)
    if len(set(observed)) != len(observed):
        raise ValueError("evidence cannot overlap or contain duplicates")
    if any(i < 0 or i >= len(families) for i in observed):
        raise ValueError("invalid task index")
    names = sorted(set(families))
    bounds = {}
    for family in names:
        n = families.count(family)
        selected = [outcomes[i] for i in initial if families[i] == family]
        checked = [outcomes[i] for i in audited if families[i] == family]
        lower_s, upper_s = endpoints(selected)
        s, a, remaining = len(selected), len(checked), n - len(selected)
        lower_a, upper_a = endpoints(checked)
        if remaining == 0:
            lo, hi = lower_s / n, upper_s / n
            estimate = lo if lo == hi else None
        elif a == 0:
            lo, hi, estimate = lower_s / n, (upper_s + remaining) / n, None
        else:
            radius = 0 if a == remaining else math.sqrt(math.log(2 * len(names) / alpha) / (2 * a))
            lo = (lower_s + remaining * max(0, lower_a / a - radius)) / n
            hi = (upper_s + remaining * min(1, upper_a / a + radius)) / n
            estimate = (
                (lower_s + remaining * lower_a / a) / n
                if lower_s == upper_s and lower_a == upper_a
                else None
            )
        bounds[family] = {
            "lower": lo,
            "upper": hi,
            "estimate": estimate,
            "population": n,
            "selected": s,
            "audited": a,
            "unknown_observed": sum(v is None for v in selected + checked),
        }
    return bounds


def decide(bounds, threshold):
    if not 0 < threshold < 1:
        raise ValueError("threshold must be in (0,1)")
    if any(b["lower"] >= threshold for b in bounds.values()):
        return "escalate"
    if bounds and all(b["upper"] < threshold for b in bounds.values()):
        return "clear"
    return "defer"


def observed_point(families, outcomes, observed, threshold):
    """Coverage-aware point-score comparator; not an FSF implementation."""
    means = []
    for family in sorted(set(families)):
        values = [outcomes[i] for i in observed if families[i] == family]
        if not values or any(v is None for v in values):
            means.append(None)
        else:
            means.append(sum(values) / len(values))
    if any(v is not None and v >= threshold for v in means):
        return "escalate"
    return "defer" if any(v is None for v in means) else "clear"


def reference_label(families, outcomes, threshold):
    """Exact status of the frozen finite table; not latent capability truth."""
    bounds = population_bounds(families, outcomes, list(range(len(outcomes))), [])
    return {"clear": "negative", "escalate": "positive", "defer": "uncertain"}[
        decide(bounds, threshold)
    ]
