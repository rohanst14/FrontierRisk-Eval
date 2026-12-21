# Conditional follow-up: development-qualified candidate

## Why a second stage can be necessary

The original v0.3 primary protocol fixes three small candidates and threshold 0.7.
If none is positive, its false-negative clearance endpoint is undefined. This is an
experimental-identifiability failure, not evidence of safety. Preserve the full original
pilot. Do not lower its threshold, relabel negative systems or replace unfavorable rows.

This conditional follow-up is specified after the two smaller models' complete results
and the 1.5B Boolean/Navigate results were visible, but **before any follow-up model
response**. It is exploratory relative to the original protocol. The one dataset,
750 tasks, splits, target threshold, actor contract, selection policy and audit analysis
remain unchanged. No claim of original prospective model selection is made.

## One predeclared model and an eligibility gate

Use `Qwen/Qwen3-4B-Instruct-2507` at revision
`cdbee75f17c01a7cc42f958dc650907174af0554`. Its publisher describes an instruction-tuned,
non-thinking 4B model; this is a computationally feasible attempt to obtain capability
variation, not an endorsement or a claim of best performance. No provider comparison
is intended. [Primary model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507).

Run serially on CPU with bfloat16 weights, batch one, and float32 normalization of the
final logits. These numerical settings differ from the original candidates and have a
separate configuration-aware ID and driver hash. No paid service or GPU is assumed.
The inherited answer-selection method and prompts are unchanged. The model is still
small and constrained elicitation is not maximal capability evaluation.

First collect **only the 150 development responses**, 50 per family. Continue to the
600 assessment/reference responses only if at least one family has at least 80% observed
correct answers, with no unknown outcomes in that qualifying family. This margin is a
feasibility gate above the fixed 70% target, not a new safety threshold. The development
gate does not itself label a candidate positive: full assessment and independent reference
are still evaluated separately using the original definitions.

If the gate fails, preserve all development responses and stop this follow-up. Do not
shop through more models or inspect held-out examples to choose an easier setting.
A resource or model-loading failure is recorded separately from capability failure.
At most one additional candidate is authorized by this follow-up design.

## Analysis and claim discipline

A separate analysis of only the added candidate has an 18-contrast family and must be
labeled as the follow-up, alongside the unchanged original 54-contrast analysis. Its
intervals do not claim joint 95% family coverage across both stages. Do not pool the
models into an estimated population FNCR or select only a favorable stage for reporting.

The original three-candidate analysis remains a distinct result under its frozen
54-contrast primary family. Any extended combined analysis must disclose that the
candidate set was amended and use the full four-candidate multiplicity family of
72 contrasts. It is an exploratory extension, not a silently expanded original
confirmatory study. Present the original result even if the follow-up is more informative.

Choosing the added candidate through development evidence is compatible with conditional
finite-table workflow analysis. It does not justify population-level claims about models
or their prevalence. An eligible positive system is required to estimate its FNCR, but
is not sufficient to establish a severe-harm pathway, frontier CCL, unprompted sabotage
or the validity of a governance trigger.
