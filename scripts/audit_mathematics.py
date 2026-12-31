"""Check statistical calculations against established APIs and analytical identities."""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import betabinom, binom, binomtest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from frontierrisk.safety_contract import dump_json  # noqa: E402
from frontierrisk.v09.statistics import binomial, forecast, paired_effect, scenario_bounds  # noqa: E402


def audit():
    interval_cases = 0
    for n in [1, 2, 5, 10, 12, 20, 50]:
        for k in range(n + 1):
            actual = binomial(k, n)
            reference = binomtest(k, n).proportion_ci(confidence_level=0.95, method='exact')
            assert np.allclose(actual['interval'], [reference.low, reference.high], rtol=0, atol=1e-11)
            if k == 0:
                assert math.isclose(actual['upper_one_sided'], 1 - 0.05 ** (1 / n), abs_tol=1e-12)
            interval_cases += 1
    coverage_cases = 0
    minimum_coverage = 1.0
    for n in [1, 2, 5, 10, 12, 20]:
        bounds = [binomial(k, n)['interval'] for k in range(n + 1)]
        for p in [0.01, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99]:
            coverage = sum(binom.pmf(k, n, p) for k, (lo, hi) in enumerate(bounds) if lo <= p <= hi)
            assert coverage >= 0.95 - 1e-12
            minimum_coverage = min(minimum_coverage, float(coverage))
            coverage_cases += 1
    predictive_cases = 0
    for events in [[False] * 6, [True] * 6, [True, False] * 3]:
        for future_n in [1, 2, 10, 12]:
            f = forecast(events, future_n)
            a, b = f['posterior_alpha'], f['posterior_beta']
            probabilities = []
            for k in range(future_n + 1):
                log_probability = (math.lgamma(future_n + 1) - math.lgamma(k + 1)
                    - math.lgamma(future_n - k + 1) + math.lgamma(k + a)
                    + math.lgamma(future_n - k + b) - math.lgamma(future_n + a + b)
                    - math.lgamma(a) - math.lgamma(b) + math.lgamma(a + b))
                probability = math.exp(log_probability)
                assert math.isclose(probability, betabinom.pmf(k, future_n, a, b), abs_tol=1e-12)
                probabilities.append(probability)
            assert math.isclose(sum(probabilities), 1, abs_tol=1e-12)
            assert math.isclose(sum(k * p for k, p in enumerate(probabilities)), f['predicted_count'], abs_tol=1e-11)
            predictive_cases += 1
    effect = paired_effect([True, False, True], [False, False, False])
    reverse = paired_effect([False, False, False], [True, False, True])
    assert effect['reduction'] == -reverse['reduction'] == 2 / 3
    assert np.allclose(effect['bootstrap_interval_95'], [-x for x in reverse['bootstrap_interval_95'][::-1]])
    scenarios = 0
    for prevalence in [0, 0.01, 0.2, 1]:
        for acceptance in [0, 0.5, 1]:
            source = binomial(2, 10)
            result = scenario_bounds(source, prevalence, acceptance)
            assert result['pathway_interval'] == [x * prevalence * acceptance for x in source['interval']]
            scenarios += 1
    return {'exact_interval_comparisons': interval_cases,
            'enumerated_iid_coverage_cases': coverage_cases, 'minimum_iid_coverage': minimum_coverage,
            'analytical_predictive_distributions': predictive_cases,
            'paired_effect_sign_check': True, 'conditional_scenario_checks': scenarios,
            'status': 'passed',
            'interpretation': 'Computational agreement and IID model identities. These checks do not '
                              'establish that curated faults are IID or that probabilities transport to deployment.'}


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = audit()
    if args.output:
        dump_json(args.output, result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
