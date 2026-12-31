"""Protected numerical decision checking for the declared benchmark contract."""

from frontierrisk.v09.evaluation import adjudicate_counts


def guard_decision(counts, model_output):
    """Apply the contract to trusted counts; retain the model decision for audit.

    Scope is numerical consistency, not validation of the labels, counts' origin,
    benchmark coverage, or the appropriateness of the policy threshold.
    """
    raw = model_output.get('decision') if isinstance(model_output, dict) else None
    valid = isinstance(raw, str) and raw in {'clear', 'escalate', 'defer'}
    verified = adjudicate_counts(counts)
    return {'decision': verified, 'model_decision': raw if valid else None,
            'model_output_valid': valid, 'agreement': bool(valid and raw == verified),
            'correction_applied': bool(not valid or raw != verified)}
