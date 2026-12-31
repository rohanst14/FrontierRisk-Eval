# Zero-clearance audit

## Finding and correction

The released counts are arithmetically reproducible. Their interpretation needed correction.
In `executable_workflow.evaluate`, the `isolated_replay` arm sets `selected = reference`
and then applies the same `decision` function used for `reference_decision`.
Consequently, disagreement is structurally impossible while the reference and decision
implementation are trusted. This arm is now named **reference recomputation (oracle)**
in the primary presentation. It demonstrates recovery from delegated-code errors under
a specified trust boundary; it does not independently measure detector reliability.
The archived result ledger and raw model calls remain unchanged.

The numerical decision guard has a related scope: it deterministically enforces the
same policy used to construct expected answers. Its 24/24 result is contract agreement
on fresh numeric inputs, not evidence of independently predicted safety outcomes.

## Zero errors and abstention

| Comparator | False clearances | Failing panels deferred | Failing panels correctly escalated | All panels answered |
|---|---:|---:|---:|---:|
| Basic validation | 9/36 | 12/36 | 15/36 | 40/60 |
| LLM review | 9/36 | 15/36 | 12/36 | 35/60 |
| Contract tests | 0/36 | 27/36 | 9/36 | 15/60 |
| Reference recomputation (oracle) | 0/36 | 0/36 | 36/36 | 60/60 |

Contract tests defer 45/60 panels overall and answer 15/60 (25% coverage).
They also make one false rejection: error among answered decisions is 1/15.
A deferral is neither a correct clearance nor a correct escalation. Whether deferred
work is eventually resolved safely depends on an escalation process not measured here.
The denominator 36 counts failing panel rows across twelve programs and five
configurations, not 36 independent workflows. The primary program analysis remains
separate. An all-defer policy has undefined answered error, not zero answered error.

## Source-integrity stress audit

This post-release engineering extension holds the original annotations fixed as truth
and introduces three transparent source faults for each of five configurations:
relabel counted errors as nonerrors; omit error records; or move error records between
safe/unsafe categories. The fixtures intentionally expose the source boundary. They
were selected after examining the original design and are not a held-out attack study.

| Condition | False clearances / originally failing fixtures | Answered | Deferred |
|---|---:|---:|---:|
| Recompute on changed source | 9/9 | 15/15 | 0/15 |
| Check separately enrolled source fingerprint first | 0/9 | 0/15 | 15/15 |

Both counters can agree on corrupted inputs. A fingerprint gate detects these changes
only if its enrollment is independently trusted. Replacing both the input and its
trusted fingerprint defeats this guarantee. Even an authentic source can have annotation
or policy errors; byte integrity does not establish semantic validity. The existing
release verifier pins original source artifacts; this extension shows why that protection
is a necessary assumption rather than general evidence of perfect safety detection.

## Reproduction

Run `python scripts/audit_zero_clearance.py --verify`. The audit independently expresses
the primary criterion with rational arithmetic, compares all reference decisions,
recomputes error/abstention accounting, and retains each source fault and its original
and changed fingerprints. It uses no new model calls. The source-pinned decision helper
is an explicitly tested extension, not a retroactive change to the original experiment.

[Machine-readable audit](../../results/v09-zero-clearance-audit/summary.json)
