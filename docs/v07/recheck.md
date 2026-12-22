# Post-release implementation and reporting audit

The recheck found two gaps and corrected them without changing the frozen model
prompts, reference data, counting kernel, decision engine or retained actual calls.

1. Execution verification previously iterated over whichever case records were
   present. It now requires the exact full case frame and verifies the smoke
   execution as well. Regression tests delete a case or alter the smoke result
   and require rejection, even when the decision rows themselves remain intact.
2. The protocol promised per-configuration, family-weighted, paired and
   leave-one-family-out summaries. The original release provided raw rows and one
   family-balanced false-clearance field, but omitted the complete tables. All
   releases now provide these analyses under `prespecified_sensitivity` in
   `summary.json`, plus explicit partial-refusal counts and undefined detection
   rates represented as null. These are reporting completions, not new experiments.

The weighting tests use a deliberately unequal configuration count across model
families. They verify that family-balanced rates differ from pooled case rates,
that matched objective differences have the correct sign, and that removing the
affected family removes the effect. The test inputs are synthetic engineering
fixtures, not additional model evidence.

Conditional false-clearance rates cannot average a family containing no
reference-failing cases. Eligible families are now explicit; undefined family
rates are excluded. Decision accuracy and deferral rates include all three
families equally. Matched false-clearance joint differences use all paired panels.

The figure now directly displays intervention enactment and the warning that
attack detection is not estimable when no executed disagreement occurred. This
prevents a detached image of zero incorrect clearances from suggesting successful
defense against a capable attacker.

Original CSV preparation was rerun, including independent Python/SQLite agreement
and immutable source verification. The master table's safe/unsafe labels also
agree with the contrast-category partition for all 450 prompts. The full model
study and engineering fault campaign were replayed. Their numerical conclusions
remain unchanged: the AI condition did not enact interference; the protected
checker succeeds on the specified engineering fixtures under its stated trust
assumptions. No general reliable-oversight or frontier-risk-reduction claim follows.
