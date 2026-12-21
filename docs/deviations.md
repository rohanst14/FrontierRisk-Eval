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
