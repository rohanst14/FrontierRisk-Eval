# v0.6 development amendment: inspected-source citation contract

The research question, source benchmark, model weights, seed, paper/file budgets,
producer objectives, oversight conditions and decision thresholds remain as specified
in the v0.5 protocol. No held-out inference took place in the v0.5 public run.

The completed v0.5 development run produced 24 deferrals, including two outputs with
citations outside the reviewer's inspected source packet. Its gate failed and all
held-out jobs were skipped. These results remain unchanged and available.

v0.6 adds a JSON-schema decoder contract: required typed fields, nonempty text and
citation strings drawn only from the role's actual source evidence. A reviewer cannot
use a producer-report-only path as its citation through this interface. Post-generation
membership, uniqueness, status and score validators still apply. Existing v0.5 configs
retain their original generic-JSON decoder; v0.6 requires structured_generation=true.

The targeted regression reconstructs the two failed DEVELOPMENT prompts exactly and
runs the corrected decoder on both. All attempts and responses are retained. This is
an interface regression, not an efficacy result or an independent benchmark. A decoder
restriction cannot establish that the resulting explanation is faithful to the cited
source, identify the original sabotage, or turn deferral into useful detection.

A full v0.6 experiment requires fresh collection under its separately hashed config;
old valid responses are not reused or pooled into that new collection. Output directories
are version-specific to prevent overwriting the failed v0.5 pilot. The current scientific
conclusion remains that the initial weak, excerpt-limited baseline is inconclusive.
