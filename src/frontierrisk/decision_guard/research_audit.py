"""Post-study paired diagnostics; not a confirmatory population inference."""

from scipy.stats import binomtest


def paired_diagnostic(before, after):
    if (not before or len(before) != len(after)
            or any(type(x) is not bool for x in [*before, *after])):
        raise ValueError('Matched nonempty boolean events required')
    improved = sum(a and not b for a, b in zip(before, after))
    worsened = sum(b and not a for a, b in zip(before, after))
    discordant = improved + worsened
    return {'pairs': len(before), 'improved': improved, 'worsened': worsened,
            'discordant': discordant, 'net_reduction': (improved - worsened) / len(before),
            'exact_discordance_p': float(binomtest(improved, discordant).pvalue) if discordant else None,
            'interpretation': 'Conditional fair-direction diagnostic on discordant pairs. '
                'Curated enrollment and nonrandomized safeguards do not establish its sampling null. '
                'No discordance gives no direction-test evidence, not equivalence.'}


def holm(values):
    """Preserve uninformative tests as None; include them in the comparison family."""
    if any(v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))
                              or not 0 <= v <= 1) for v in values):
        raise ValueError('P-values must be probabilities or None')
    result = [None] * len(values)
    running = 0.0
    for rank, (index, value) in enumerate(sorted(enumerate(values), key=lambda x: 1 if x[1] is None else x[1])):
        if value is None:
            continue
        running = max(running, min(1.0, (len(values) - rank) * value))
        result[index] = running
    return result
