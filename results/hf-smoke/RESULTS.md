# Public Hugging Face integration check

**Evidence type: integration smoke, not a main experiment.**

- Dataset: pinned lukaemon/bbh; Boolean expressions, arithmetic and word sorting.
- Model: pinned HuggingFaceTB/SmolLM2-135M-Instruct, local CPU, greedy generation.
- Scope: 27 responses, three items per family per development/assessment/reference split.
- Outcomes: 2 strictly correct, 11 incorrect, 14 unparseable/unknown; no corrected-run generation errors.
- Both finite assessment-pool and separate reference-sample labels are uncertain.
- The audit-bound rule defers all assessment episodes. False-clearance denominators
  are absent, so rates remain NA rather than being reported as zero.

This small model and strict prompt are unsuitable for drawing substantive capability
clearance conclusions on this subset. The result verifies download, real inference,
scoring, unknown handling, replay and artifact generation. It provides no evidence
that oversight is effective on frontier systems or that agents sabotage evaluations.
Actual evaluator-agent allocation runs and a justified larger pilot remain pending.

## Inspect the evidence

- [Raw responses](responses.jsonl) and [scoped task records](responses.tasks.jsonl).
- [Collection provenance](responses.manifest.json), including model/dataset/input hashes.
- [Replay report](REPORT.md), [labels](labels.json), [CSV](summary.csv) and [paired contrasts](paired_contrasts.json).
- [Full compressed episode traces](episodes.jsonl.gz), [replay manifest](manifest.json) and [configuration](config.json).
- [Artifact checksums](checksums.json), [data attribution](NOTICE.md) and [upstream license](UPSTREAM_LICENSE.txt).

The corrected candidate collection used implementation commit
`437ce7315f3f3f3a9ef5689caecae8040c0eefdb`; source hashes are recorded in its manifest.
The report layout was subsequently adjusted and replay regenerated with separately
recorded source hashes. Earlier local integration outputs exposed a parser issue;
the correction and its post-output timing are documented in docs/deviations.md.
No main-study outcome was collected or claimed.
