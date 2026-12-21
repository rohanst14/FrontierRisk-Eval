# Theory and assumptions

These are elementary analytical foundations, not claims of novel mathematics.

## Missing coverage

If the evaluated region has known population mass r, then
`p = r p_observed + (1-r) p_missing`. Without assumptions on the omitted region,
`p` lies in `[r p_observed, r p_observed + 1-r]`. Repeating already-covered items
cannot identify the missing term. A target population and known r are required.

## Protected audit

For a fixed family of N outcomes let S be an initial selection of size s and A an
independently uniform audit of size a from the remainder. Then

    estimate = (sum_S y + (N-s)/a * sum_A y) / N.

The expected audit sum is a/(N-s) times the remaining total, proving conditional
design-unbiasedness even if initial sampling is biased. With unknown correctness
retain lower/upper completions. A fixed-budget Hoeffding radius
`sqrt(log(2 J / alpha)/(2 a))` for J families, combined with exact selected totals
and a union bound, gives simultaneous conservative finite-pool bounds.

With no audit the remaining outcomes retain [0,1]; with complete remaining coverage
use exact endpoints. Unknown observations retain [0,1] even at full coverage.
Audits must be uniform within family; outcome-dependent selection or a compromised
audit pool invalidates the argument. Conservatism may make these bounds costly.

## Decisions

Escalate when any lower bound reaches tau. Clear only when all upper bounds are
below tau. Otherwise defer. On the simultaneous coverage event, an actually
above-threshold finite family cannot be cleared. This is a repeated-sampling
statement about the frozen assessment pool, not a posterior safety probability,
latent maximum capability, a different reference population or optional stopping.

## Downstream harm

For capability Z, false clearance F, exposure E and severe harm H in one pathway:

    P(Z,F,E,H) = P(Z) P(F|Z) P(E|Z,F) P(H|Z,F,E).

The sandbox addresses an analogue of the second term. All other terms require
additional evidence; do not replace them by unjustified independent barrier rates.

## Sources

- [Hoeffding (1963)](https://doi.org/10.1080/01621459.1963.10500830), bounded-variable concentration including sampling without replacement.
- [Waudby-Smith and Ramdas (2020)](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html), finite-population and sequential inference.
- [NIST AI 800-3](https://doi.org/10.6028/NIST.AI.800-3), fixed-benchmark versus generalized performance and dependence.
- [Miller (2024)](https://arxiv.org/abs/2411.00640), pairing, clustering and planning.
