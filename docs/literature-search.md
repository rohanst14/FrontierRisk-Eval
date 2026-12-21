# Literature-search record

Date of this update: **2026-12-21**. This is a targeted critical search and citation
review supporting the protocol, not an exhaustive systematic review or a claim of
having read every cited paper in full. Primary sources are used for substantive
methodological claims. Model cards and software documentation are implementation
sources, not counted as independent research studies.

## Questions guiding inclusion

1. What prior work already studies evaluation, research or oversight interference?
2. How are full safety protocols assessed against an adversarial component?
3. Which statistical guarantees survive selective sampling from a finite task pool?
4. How should abstention, uncertainty, cost and safety-case assumptions affect decisions?

Include papers that directly inform a threat model, intervention, reference construction,
inferential assumption or decision endpoint. Exclude sources that only report leaderboard
accuracy without informing those questions. Follow relevant references across safety
assessment, statistical sampling, selective prediction and risk-limited auditing.

## Search families and methodological consequences

| Search family / representative terms | Sources retained | Consequence |
|---|---|---|
| `sabotage evaluations frontier models`, `automated researchers sandbag`, `AI R&D sabotage` | Sabotage Evaluations; Automated Researchers Can Subtly Sandbag; CTRL-ALT-DECEIT; safety-research sabotage study | Scope the attack and distinguish assigned objectives from natural propensity |
| `AI control`, `evaluations based safety cases`, `control safety case` | AI Control; scheming safety-case paper; control safety-case sketch | Evaluate protocols, expose assumptions and keep deployment transport separate |
| `adding error bars evals`, `benchmark generalization uncertainty`, `statistical power NLP` | Miller; NIST AI 800-3; Card et al. | Pair comparisons, plan conditional precision and avoid model pseudo-replication |
| `confidence sequences sampling without replacement`, `exact binomial confidence limits` | Waudby-Smith & Ramdas; NIST | Use finite-population exact inversion and name the fixed-horizon limitation |
| `selective classification`, `conformal risk control`, `conservative statistical audits` | Geifman & El-Yaniv; Angelopoulos et al.; Stark | Risk/coverage and audit guarantees are precedents, not new discoveries here |
| `Horvitz Thompson sampling without replacement`, `doubly robust policy evaluation` | Horvitz & Thompson; Dudík et al. | Known sampling designs offer alternatives; do not claim audits are necessary or optimal |
| `BBH chain of thought`, `tinyBenchmarks`, `capability elicitation guidelines` | BBH; tinyBenchmarks; elicitation guidance | Justify exact task checks and distinguish cheap answer selection from maximum capability |

## Depth and evidence handling

The framework PDFs supplied for the original motivation and the earlier local critical
review informed the initial research direction. The repository literature map focuses
on transferable methodology, rather than an employer-specific application. Search
results were checked against original author pages, papers or official proceedings;
recent additional connections were screened through their abstracts and relevant source
material. They motivate limitations or future comparisons, not claims of completed
replications. Source links in the literature map let a reviewer inspect the originals.

For each retained connection, extract the evaluation target, actor/control powers,
reference meaning, statistical unit and assumptions that transfer—or fail to transfer—to
this experiment. The protocol specifies the implemented choices. Broader similarity of
research motivation is not evidence that a paper's empirical result applies here.

No exact novelty claim follows from this search. In particular, evaluation sabotage,
protected auditing, selective decisions and exact discrete confidence intervals all
precede this project. The empirical contribution must be judged on the implemented
interventions, observed failure modes, robustness and cost. A wider review and realistic
research-workflow replication remain requirements for a stronger publication claim.
