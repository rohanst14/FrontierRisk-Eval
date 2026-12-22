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
