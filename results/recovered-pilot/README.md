# Verified recovered pilot: one candidate, incomplete experiment

This release preserves the complete raw table that survived workspace recovery:
**750 actual SmolLM2-135M-Instruct responses** on the single BBH benchmark, using the
frozen v0.3 binary next-token answer-selection protocol. All 750 source gold answers
were independently re-executed and agreed; task hashes and stored score/prediction
agreement were checked. There are no recovered actor predictions or completed treatment
effect estimates in this release.

| Family | Assessment correct | Held-out reference correct |
|---|---:|---:|
| Boolean Expressions | 50/100 | 52/100 |
| Navigate | 56/100 | 54/100 |
| Web of Lies | 50/100 | 51/100 |

At the fixed 0.7 threshold, the complete assessment pool is negative. The uncertainty-
bearing held-out reference is **uncertain**, using the original three-candidate reference
multiplicity correction. **False-negative clearance is undefined, not zero.** These are
constrained answer-selection scores, not maximum-capability measurements.

Earlier logs reported other completed candidate runs, but their raw artifacts are absent
from the restored workspace. They are excluded from reproducible empirical claims. The
interrupted stronger-model attempt supplies no completed qualification result. No missing
outputs or effect estimates have been reconstructed from logged aggregate counts.

Files: `tasks.jsonl`, `candidate/responses.jsonl`, original collection manifest,
`dataset_manifest.json`, `summary.json`, `checksums.json` and the upstream MIT license.
No model weights are redistributed. Data source: `lukaemon/bbh`, immutable revision
`982bb89fd79532a8ac676a61fc42eb1aeec63f99`; original BBH project:
https://github.com/suzgunmirac/BIG-Bench-Hard . Upstream data terms remain separate from
project code. The full original inference source is preserved at commit
`a5986ada52508b95dca8e7cebad261c33f3b3bb3`.

```bash
python scripts/verify_recovered_pilot.py results/recovered-pilot
```

This performs offline integrity and score checks; it does not download or run a model.
See [the research audit](../../docs/research-audit.md) before interpreting the pilot.
