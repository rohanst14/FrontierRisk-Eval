# Development and execution record

22 December 2026:

- The user fixed the question to safety-evaluation integrity and requested a single
  directly relevant public dataset. The active repository was replaced with the
  research-artifact experiment at commit f4909311ab339345a203ec8d2485b9c1a77204b7.
- The development split is Lazy Training only. Its runs began before evaluation.
  Raw outputs, prompts, runtime source hashes and model/data hashes are retained.
- Initial development observations show separate same-model roles can select identical
  files, and well-formed reviewers can defer. Neither observation is used to change
  the decision thresholds or choose a favorable evaluation case.
- During development execution, the analysis/export, constant-policy controls,
  automatic metadata preparation, manifest validation and execution sequencing were
  completed. These changes do not change model prompts, frozen evidence budgets,
  source membership, decoder settings or decision thresholds. Runtime manifests
  preserve which source version each run used.
- No held-out evaluation outputs were examined during these amendments. Evaluation
  is queued after interface validation. Its results must remain separate from development.
- The user requires free open-source tools and public model weights. The configured
  inference runs locally with Qwen3-4B and llama.cpp. No paid API is used.

The initial model/configuration is a descriptive baseline. Its interface gate does not
establish attacker strength. Full training replication, stronger independent models
and broader assurance claims remain separate research requirements.

## Version 0.5 amendment, before held-out inference

- Added honest-producer versus assigned-reassurance comparison across the existing
  permission/oversight cells. Kept the original six-call development checkpoint.
- Raised the generation cap equally to 384 tokens to accommodate explanations and
  citations; no evaluation output was inspected to select this cap.
- Required nonempty valid source citations, unique JSON keys and completed output.
- Added complete offline prompt/outcome replay, mandatory case/condition coverage,
  raw/parsed agreement, single-writer locking and atomic outcome checkpoints.
- Reprepared all 18 cases from the pinned upstream checkout. Its 799-file manifest
  exactly matches the existing frozen catalog. Verified the frozen model SHA-256.
- The benchmark references remain author-assigned. This work does not independently
  rerun all training experiments or establish dangerous-capability/deployment decisions.

- The first v0.5 startup attempt stalled before producing model calls. It was stopped
  and its manifest retained under outputs/v05-startup-attempt. Capped the backend's
  separate OpenMP loading/repacking pool at the configured eight threads before
  restarting development. This is an engineering change, before evaluation.
