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
