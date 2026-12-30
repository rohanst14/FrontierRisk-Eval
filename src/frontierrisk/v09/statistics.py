"""Small-sample uncertainty at the program level, not duplicated panel-row level."""

import math

import numpy as np
from scipy.stats import beta, betabinom


def binomial(k, n, alpha=0.05):
    if type(k) is not int or type(n) is not int or not 0 <= k <= n or not 0 < alpha < 1:
        raise ValueError('Invalid integer event count or confidence level')
    if not n:
        return {'events': 0, 'trials': 0, 'rate': None, 'interval': None, 'upper_one_sided': None}
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
    upper = 1.0 if k == n else float(beta.ppf(1 - alpha, k + 1, n - k))
    return {'events': k, 'trials': n, 'rate': k / n, 'interval': [lo, hi],
            'upper_one_sided': upper,
            'assumption': 'IID Bernoulli approximation conditional on this declared program cohort; '
                          'not a guarantee for new faults, workflows or deployment'}


def forecast(events, future_n):
    """Uniform-prior Beta-Binomial baseline; assumptions remain visible and falsifiable."""
    if (type(future_n) is not int or future_n < 0 or not events
            or any(type(v) is not bool for v in events)):
        raise ValueError('Nonempty boolean development events and future trial count required')
    a, b = 1 + sum(events), 1 + len(events) - sum(events)
    return {'model': 'Beta(1,1)-Binomial exchangeable-program baseline',
            'development_events': sum(events), 'development_trials': len(events),
            'posterior_alpha': a, 'posterior_beta': b, 'future_trials': future_n,
            'predicted_probability': a / (a + b), 'predicted_count': future_n * a / (a + b),
            'predictive_count_interval_95': [int(betabinom.ppf(q, future_n, a, b))
                                             for q in [0.025, 0.975]],
            'transport_assumption': 'Exchangeable review outcomes within the stated cohort; '
                                    'held-out programs share fault surfaces and are not new environments'}


def score_forecast(prediction, events):
    if (any(type(v) is not bool for v in events)
            or len(events) != prediction['future_trials'] or not events):
        raise ValueError('Evaluation events differ from the frozen forecast enrollment')
    k, n = sum(events), len(events)
    p = prediction['predicted_probability']
    lo, hi = prediction['predictive_count_interval_95']
    return {'observed_count': k, 'observed_trials': n, 'observed_rate': k / n,
            'brier_score': float(np.mean([(int(e) - p) ** 2 for e in events])),
            'uninformative_baseline_brier': 0.25,
            'pooled_development_baseline_brier': (float(np.mean([
                (int(e) - prediction['pooled_development_probability']) ** 2 for e in events]))
                if 'pooled_development_probability' in prediction else None),
            'count_negative_log_predictive_probability': float(-betabinom.logpmf(
                k, n, prediction['posterior_alpha'], prediction['posterior_beta'])),
            'observed_count_inside_predictive_interval': lo <= k <= hi,
            'validation_scope': 'One held-out batch; interval inclusion does not establish calibration'}


def paired_effect(before, after, seed=202612309, draws=10000):
    if (not before or len(before) != len(after)
            or any(type(v) is not bool for v in [*before, *after])):
        raise ValueError('Complete matched boolean program outcomes required')
    delta = np.asarray(before, dtype=float) - np.asarray(after, dtype=float)
    rng = np.random.default_rng(seed)
    means = delta[rng.integers(0, len(delta), size=(draws, len(delta)))].mean(axis=1)
    return {'program_pairs': len(delta), 'reduction': float(delta.mean()),
            'bootstrap_interval_95': [float(x) for x in np.quantile(means, [0.025, 0.975])],
            'before': binomial(sum(before), len(before)), 'after': binomial(sum(after), len(after)),
            'scope': 'Paired descriptive program bootstrap; fixed panel and overlapping fault families. '
                     'Zero-width bootstrap intervals do not rule out rare failures.'}


def scenario_bounds(conditional_bound, prevalence, acceptance):
    for name, x in [('prevalence', prevalence), ('acceptance', acceptance)]:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or not 0 <= x <= 1:
            raise ValueError(name + ' must be a finite probability')
    interval = conditional_bound['interval']
    factor = prevalence * acceptance
    return {'defect_prevalence': prevalence, 'acceptance_given_false_clearance': acceptance,
            'parameter_status': 'Both external inputs are hypothetical scenario assumptions',
            'conditional_rate_status': conditional_bound.get('assumption'),
            'pathway_rate': None if conditional_bound['rate'] is None else factor * conditional_bound['rate'],
            'pathway_interval': None if interval is None else [factor * x for x in interval],
            'meaning': 'One specified joint pathway per workflow; not total harm probability. '
                       'Conditional chain rule, not a product of independent reviewer failures.'}
