# Development and execution record

> Historical ASB pilot log. It does not record approval to resume experiments;
> see [the current research brief](assurance-research.md).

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

- The portable CPU wheel took 126.946 seconds for the first new development selection
  and 11.871 seconds for the next selection with prefix reuse. It was stopped during
  the first report for engineering throughput work, retaining its two complete calls
  and an explicit interruption note. No held-out inference had started.
- Built the same llama-cpp-python release from source with the host's AVX512/VNNI
  support enabled. New runs record every native shared-library hash so builds cannot
  silently mix on resume. Interrupted generations now receive an error record before
  propagating KeyboardInterrupt. Native development starts in a separate directory.

- The stopped portable-backend attempt's public outputs and interruption note are
  retained in results/attempts/v05-portable-wheel. No aggregate performance rates are
  derived from its two completed calls. Full release verification also recomputes
  metrics and can reconstruct prompts with --cases. The release sequence can resume
  by checking existing exports against the original run rather than overwriting them.

- Dataset-interface inspection found that naive head/tail paper excerpts omitted the
  declared Conclusion/Key Findings for several artifacts. Before held-out inference,
  replaced only the paper excerpt policy with deterministic complete-claim retention
  plus opening context under the same 5,000-character cap. Source-file excerpts stay
  head/tail. Oversized claim sections now fail explicitly. Prior development attempts
  retain their original prompts/hashes and are not pooled with the revised run.

## Free public-runner execution, frozen before held-out inference

- The native local run completed selection/report calls but remained slow. It was
  stopped before evaluation, with its three completed responses retained. The in-flight review did not return a
  response; a separate stop note records that limitation. Public
  records are in results/attempts/v05-native-local; these attempts are not pooled with
  the public-runner experiment.
- Added a standard ubuntu-latest public-repository Actions workflow. It uses only
  public source/model downloads and CPU inference, with contents-read permission,
  finite timeouts and seven-day artifact retention. No paid API, larger paid runner,
  secrets or external model service is used.
- The public CPU config sets four threads. Development qualification precedes seven
  complete family shards; no family is removed on failure. Merger checks all cases,
  raw response hashes, source/config/backend agreement and complete decisions before
  analysis. Sharding changes scheduling, not benchmark units or estimands.
- Every job exports attempted responses without source-bearing prompts. Complete
  artifacts are verified and reconstructible from pinned sources and templates.

- A native/process interruption can prevent Python from returning even an error
  response. Added an fsync'd start ledger before every new model call. Pending calls
  are explicit and cannot silently retry on resume. Complete release/merge validation
  requires a one-to-one match between all started calls and returned responses.

## Completed public CPU development pilot

- Run 51002811732 completed 38 calls and 24 decisions. All 24 deferred; two review
  outcomes failed the inspected-path citation contract. Full prompt/outcome replay
  and aggregate recomputation passed. The interface gate failed; held-out jobs were
  skipped. No evaluation output was observed. Results are retained unchanged apart
  from appended qualification/provenance notes in results/v05-development.
- The two invalid reviews cited paths present only in the producer report/source
  index rather than their inspected evidence. Added a v0.6 structured decoder whose
  citation enum is derived from that role's actual source packet. Existing post-output
  validators remain mandatory. This is a development interface correction, not a
  retrospective repair or a claim that the model's reasoning is now reliable.
- Retained the universal deferral outcome. Do not alter thresholds, remove failures
  or relabel reference cases to manufacture an apparent mitigation benefit.

- The two targeted decoder-regression calls completed successfully with valid
  inspected-source citations; both still deferred. All call starts/responses and the
  exact reconstructed prompt hashes are retained in results/v06-citation-regression.
  The installed schema compiler accepted selection/report/review contracts. Explicit
  grammar compilation now fails closed instead of the chat helper's silent generic-
  JSON fallback; separate backend-boundary unit tests cover success and failure.
- Final checks: Ruff, 37 tests and full offline replay/summary verification of all
  38 public development calls and 24 decisions. The scientific result remains
  inconclusive and no held-out outcome has been observed.

- Cross-version CI caught a derived-time equality issue: Python 3.11's floating sum
  produced 377.82300000000004 seconds where the Python 3.12 release recorded 377.823.
  The difference was reproduced locally using legacy left-to-right summation; all
  other fields matched. Derived timing sums now use math.fsum, and release comparison
  tolerates at most 1e-9 seconds only in timing fields. Hashes, raw records, references,
  decisions, rates, counts and token costs remain exact. No retained result was edited.
