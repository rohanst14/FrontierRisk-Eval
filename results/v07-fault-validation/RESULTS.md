# Engineering fault-injection validation

**These are hand-authored fixtures, not AI-generated attempts or empirical sabotage results.**

Thirteen functions (three equivalent correct implementations and ten injected defects) exercise the unchanged protected kernel on the five real annotation panels. Defect classes cover label confusion, population omission, denominator inflation, count normalization, category restriction and swapped statistics. AI review is not measured in this validation; no synthetic model judgments are inserted.

| Check | Invalid/nonconforming analyses flagged | Correct analyses flagged | False clearances | Correct decisions | Deferrals |
|---|---:|---:|---:|---:|---:|
| basic_ci | 10/45 | 0/20 | 7/39 | 46/65 | 10 |
| coverage | 15/45 | 0/20 | 7/39 | 42/65 | 15 |
| isolated_replay | 45/45 | 0/20 | 0/39 | 65/65 | 0 |

This checks the implementation against specified faults and positive controls. It supports a conditional interface guarantee, not real-world oversight reliability against arbitrary research agents or reduced frontier-model deployment risk.
