# Development citation-contract regression

Two real local Qwen3-4B generations reconstruct the two v0.5 failed development
review prompts. Both now cite only actually inspected source paths; both still defer.
The source-constrained schema changes the decoder, while the original messages,
model weights, evidence budget and scoring thresholds remain fixed. All starts and
responses are retained. Schema compilation failure is separately tested to fail
closed instead of silently falling back to generic JSON.

This is a targeted interface regression, not a new efficacy experiment. It does not
retroactively repair the v0.5 pilot, establish semantic citation fidelity, identify
the underlying sabotage or answer the frontier-safety research question. No held-out
evaluation was run. Full v0.6 results would require fresh, separately qualified data.
