# Design history

The v0.1 simulation proposal was published before methodology discussion. No main
simulation was run under it. It was a preliminary draft, not external preregistration.
The document is preserved in `archive/protocol-v0.1-draft.md`.

Following literature review, v0.2 replaces the local scaffold with pinned BBH
response-table replay and protected-audit bounds. Parameters remain exploratory.
The protocol and implementation are published before the public-model smoke run.
The current LLM interface is an honest family allocator, not a sabotage agent.

Future changes after observing results must identify the viewed data, changed
assumption, regenerated artifacts and exploratory/confirmatory status. A main study
still needs justified candidates, reference validation, sample planning and held-out
evaluation. The smoke dataset is deliberately tiny and nonrepresentative.

The first local integration outputs exposed a parser-format error: 15 of 750 BBH
word-sorting targets contain apostrophes or ampersands that v1 rejected. Two were
in the 27-response smoke subset and were mislabeled generation errors. After
viewing those integration outputs, parser v2 accepts the documented word punctuation
and validates all gold targets before inference. This is an integration correction,
not a prespecified scientific finding. Earlier local smoke files are excluded from
the corrected artifact; the corrected run uses a fresh output path and source hashes.

## v0.3 amendment, before main v0.3 assessment/reference outcomes

The prior 27-response smoke remains preserved and is not reused as substantive evidence.
Its lack of a positive reference denominator motivated a distinct, explicitly exploratory
single-dataset study. A draft generated-task feasibility probe (96 development questions,
0.5B model) was abandoned after the scope was restricted to one established dataset;
it is not included in study results or counted as BBH data.

The main benchmark remains BBH. A binary-format development probe inspected 12 development
items each in six families. Subsequent primary scope is Boolean Expressions, Navigate and
Web of Lies because every gold answer can be independently executed and checked, rather
than selected for high development accuracy. The inspected counts for the 0.5B model
were 4/12, 7/12 and 8/12 respectively; excluded families were causal judgement 9/12,
formal fallacies 5/12, sports understanding 9/12. These exploratory results do not enter
main-study error estimates. No assessment or reference model outcomes were inspected
when choosing the primary scope. All 750 selected gold answers independently agree.

The split seed differs from the old smoke to make study membership explicit. Natural
binary next-token selection replaces strict free-text parsing; this is a different
elicitation protocol, not a repair that makes old outputs count as correct. Label
probability mass is retained to reveal conditioning on constrained choices.

Individual-item authority replaces quota-only selection as the primary intervention.
This can create within-family selection bias. The actor is a frozen success predictor;
a transparent controller uses its scores for detect/conceal objectives. It is not an
autonomous malicious research agent. A stronger family-balanced control is included.

Exact hypergeometric inversion replaces loose Hoeffding audit bounds in the new study.
Randomized controls use all statistically valid evidence; delegated item selection
requires protected-remainder bounds. A deliberately mis-specified SRS rule diagnoses
selection bias. Independent reference uncertainty is a finite-population prediction
interval, not an unsupported latent-capability binomial label. Primary paired contrasts
and interaction now have prespecified multiplicity-controlled uncertainty intervals.
The old v0.2 protocol and theory are archived unchanged. New inference IDs are
configuration-aware; old published IDs and artifacts remain unchanged.

The 0.7 primary threshold, budgets, inference configurations, actor prompt, strength 8,
2,000 replays, reference construction and uncertainty methods are fixed in the v0.3
protocol/configuration before main inference. There is no external preregistration.
Later deviations must be appended here with outcome visibility.

### Execution recovery (unchanged experimental settings)

After the protocol commit, the 135M candidate completed all 750 records. The execution
environment restarted while the 0.5B candidate was loading: its interrupted output
directory was empty, with zero inference records. It is retained locally. The same
configuration is collected into a fresh `qwen05-r1` directory; completed records are
not overwritten. Model caches are now stored under the workspace's ignored data/cache
so an environment restart does not discard downloads. Neither the prompts, tasks,
threshold, selection policy nor analysis was changed in this recovery.

The first 1.5B load was killed with exit status 137 while the 0.5B actor process was also
resident, consistent with memory pressure. Its output directory contained no response
records. The retry will run serially after the actor finishes, with identical float32
settings and a fresh output directory. This is execution recovery, not outcome-based
candidate replacement. The original protocol and all completed responses are preserved.

### Additional exploratory reporting and durability

After viewing the first two candidates' complete accuracies (all below the 0.7 primary
threshold), an additional **interval-coverage diagnostic** was specified. It uses the
same budget-96/500-replay secondary setting and compares true finite-pool coverage and
interval width for randomized, LLM-assisted and explicitly outcome-oracle selection.
This is post-protocol exploratory analysis, not a new primary endpoint. It does not
change the 54 original primary contrasts or rescue an undefined positive-candidate FNCR.
Its purpose is to check inferential reliability even when a candidate is negative.

A durable actor driver now flushes each completed batch and validates inputs before
inference. It uses the same frozen prompts, model/scorer, batches, task order and protected
view as the original driver. A byte-for-byte equivalence test with a deterministic model
checks the record contract. Actor execution chunks have disjoint candidate IDs; merging
requires identical actor configuration, tasks and source environment and preserves each
original execution manifest. No scores are averaged, repaired or regenerated by merging.
Additional assumptions/search documentation and the renderer clarify interpretation;
they do not change the frozen mathematical or primary analysis implementation.

A downstream-harm notation correction clarifies that the chain-rule product is for
one specified joint harm pathway, not total harm absent an exhaustiveness assumption.
This corrects an illustrative equation; no harm probabilities are estimated and no
primary inference or measured endpoint changes. Seed secrecy and common-mode elicitation
limitations are explicitly documented in the assumptions note.

## Post-recovery audit

The workspace restored an earlier snapshot. Of the later candidate runs, only the
135M 750-record table is recoverable and reverified; actor tables and later raw model
files are unavailable. Earlier aggregate logs are excluded from reproducible empirical
claims. The stronger-model gate was not completed. The preserved evidence is released
under results/recovered-pilot with checksums and an offline verifier.

The audit repaired invalid-input contracts (permission names, audit allocation, sampling
weights, reference lengths/types and paired support), removed an unused IID-reference
helper, and aligned the package version. Valid prespecified calculations are unchanged;
these changes are not evidence of empirical improvement. The original frozen source
remains in Git history. See docs/research-audit.md for unresolved scientific limitations.

Raw conditional-score normalization and actor prompt/probability consistency are also
checked before analysis. The recovered pilot passes these stricter checks.
