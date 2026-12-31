# Mathematical validation

The computational audit compares the implementation with established statistical
APIs and analytical probability identities. Run `python scripts/audit_mathematics.py`.

| Component | Calculation | Independent check |
|---|---|---|
| Program-event interval | Clopper–Pearson inversion of a binomial model | SciPy `binomtest(...).proportion_ci(method="exact")` |
| Zero-event upper endpoint | `1 − alpha^(1/n)` | Closed-form identity |
| Predictive risk baseline | Beta(1,1) prior; posterior Beta(k+1,n−k+1) | Beta–Binomial probability mass and mean |
| Forecast score | Mean squared error of binary probability predictions | Brier loss, with fixed and pooled-development comparators |
| Safeguard contrast | Mean paired difference, resampling whole programs | Pair-preserving sign reversal and fixed enrollment |
| Scenario pathway | `P(D) P(F|D) P(A|F,D)` | Conditional chain rule and monotone interval scaling |

The audit also enumerates binomial-model coverage and checks that predictive
probabilities sum to one. The software therefore checks both boundary behavior
and ordinary event counts.

## Statistical interpretation

The program cohort is curated. Binomial intervals and predictive ranges describe
an explicitly assumed exchangeable-program model; their nominal coverage does
not automatically apply to new fault families or deployment environments.
Configuration and safeguard rows share programs, so the primary unit is a program,
not a panel row. The paired bootstrap preserves this unit and supplies a conditional
descriptive sensitivity interval.

For the risk scenarios, one workflow is an analysis program applied to the fixed
five-configuration panel. Its failure event is at least one false clearance.
Defect prevalence and subsequent acceptance are specified scenario inputs. The
interval transformation propagates conditional failure-rate uncertainty while
holding those inputs fixed; the scenario grid varies them explicitly.

Reference labels, exchangeability, transport and the risk budget are scientific
or governance assumptions. Computational checks verify the formulas without
substituting for evidence about those assumptions.

References: [SciPy binomial testing](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html),
[SciPy Beta–Binomial distribution](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.betabinom.html),
and [Miller, Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640).

## Small-sample sensitivity

The percentile bootstrap range is a descriptive resampling result. Four improved and zero worsened program events give a two-sided fair-direction binomial diagnostic of 0.125, even though the percentile range excludes zero. Neither quantity supplies a confirmatory population claim for curated, nonrandomized programs. See the [research review](research-review.md).
