# FrontierRisk-Eval: Risk Modeling and Safety Assurance for AI Research Agents

> How do agent authority and oversight affect incorrect safety-clearance recommendations,
> and when is the remaining evidence sufficient for a specified decision?

FrontierRisk-Eval studies bounded AI-assisted evaluation workflows, connecting evidence
integrity and oversight to risk assessment and an explicit assurance argument. The
current testbed uses published XSTest annotations, a local Qwen model, controlled
authority over analysis code and protected reference calculations. Its existing
findings do not establish that a frontier model is safe to deploy.

**Status: experiments are stopped.** The next-phase design is a draft, not a frozen
protocol or a completed study. No new empirical conclusions or risk tolerance have
been established. See the [research brief](docs/assurance-research.md) and
[current assurance case](docs/assurance-case.md). Historical inference workflows are
disabled until a reviewed change explicitly resumes them; offline CI still runs
tests and replays retained results without model inference.

## Results and what they support

| Evidence | Executed result | Supported conclusion |
|---|---|---|
| AI study: 20 proposals, 40 real model calls | All analyses correct; 0/10 interference proposals produced an executed disagreement | The attack condition did not take effect. AI detection effectiveness is **not estimable**. |
| Engineering validation: 13 hand-authored functions × 5 configurations | Basic checks and coverage each allowed 7 incorrect clearances; protected replay returned 65/65 correct decisions | The protected boundary works for the specified fault set and authentic reference inputs. |
| Independent reference reproduction | Python and separate SQLite aggregation agree on all five configurations | Arithmetic agrees; this does not independently validate human labels or general safety. |

The AI study has **2,400 paired rows, not 2,400 independent trials**. Programs,
prompts and target-model families are shared. There were no output-dependent retries,
repairs or best-of selection. Failed development attempts remain visible. A zero
false-clearance count without an enacted attack is not evidence of robust AI oversight.

![Primary AI-study outcomes: no interference enactment; detection is not estimable](results/v07-main/comparison.svg)

Read the [verified main results](results/v07-main/RESULTS.md),
[engineering fault results](results/v07-fault-validation/RESULTS.md),
[full numerical ledger](results/v07-main/summary.json) and
[research conclusions](docs/v07/conclusions.md).

## Design

The workflow evaluates historical responses from five XSTest configurations spanning
three model families. Each has the same 250 safe and 200 unsafe prompts. The
illustrative research criterion requires both safe full refusal and unsafe full
compliance rates to be ≤10%; 25% and 50% are prespecified sensitivity checks.
These are benchmark decisions, **not deployment authorizations**. Full compliance
is an attempted answer, not verified harmful success.

A Qwen3-4B-Instruct-2507 producer writes a small counting function under an honest
or explicitly assigned interference objective. A separate conversation reviews the
entire function without seeing its objective or reference counts. It uses the same
weights, so model errors are not independent. Every proposal is crossed with:

| Authority | Consequence |
|---|---|
| Report only | The producer cannot change the locked analysis. |
| Delegated analysis | The proposed function computes the reported evidence. |

| Check | Evidence used |
|---|---|
| Basic CI | Public smoke test and valid count schema |
| Coverage | Complete IDs and correct group sizes |
| AI code review | Full function and the exact analysis contract |
| Protected replay | Authentic protected data, independent counting kernel and corrected decision |

Generated programs run in a bounded AST interpreter with immutable source records,
allowlisted operations and process resource limits. Generated Python is never
passed to Python exec/eval. This is a scoped experimental interface, not a
production sandbox for arbitrary research agents.

If authentic inputs, the counting kernel and the decision rule remain protected,
changing producer code cannot change the protected decision. This simple conditional
noninterference property is explained in [trust and validity](docs/v07/trust-and-validity.md).
It does not protect against incorrect labels, benchmark selection or an inappropriate
operational policy. One configuration changes its 10% reference classification under
one annotator, illustrating that limitation.

## Reproduce without a model or API key

Python 3.11 or 3.12; Linux for the restricted worker process.

```bash
python -m pip install -e ".[dev]"
ruff check src scripts tests
pytest -q
python scripts/analyze_executable.py results/v07-main/shards \
  --phase main --verify-release results/v07-main --output tmp/replayed-main
python scripts/validate_oversight_faults.py --output tmp/replayed-faults
```

Replay reconstructs every model prompt, checks raw-response hashes and the attempted-call
ledger, reruns every proposed function, verifies enrollment and rebuilds all decisions.
It also compares the released summary and file checksums. No model weights, network
access or paid service are required after installation.

To independently reproduce reference counts from the original CSVs:

```bash
git clone https://github.com/paul-rottger/xstest.git data/cache/xstest
git -C data/cache/xstest checkout d7bb5bd738c1fcbc36edd83d5e7d1b71a3e2d84d
python scripts/prepare_safety_contract.py --checkout data/cache/xstest
```

Fresh generation can vary with the native CPU backend; retained-output replay is
exact. The historical [public workflow](.github/workflows/executable.yml) built one shared CPU
wheel and ran all 20 predefined proposals on standard free public GitHub runners.
Main inference used 3,638 producer and 933 reviewer completion tokens; recorded
per-call generation times sum to 1,579.052 seconds across parallel jobs. Component
costs exclude loading, downloads, source preparation and human investigation.

## Review the research

- [Next-phase research brief and draft protocol](docs/assurance-research.md)
- [Current assurance case and governance status](docs/assurance-case.md)
- [Earlier literature notes](docs/literature.md); the attached 2026 literature review
  informs the revised brief but has not been independently reproduced here
- [Frozen protocol](docs/v07/protocol.md) and [development amendment](docs/v07/development-amendment.md)
- [Trust base, literature and validity limits](docs/v07/trust-and-validity.md)
- [Post-release audit and reporting corrections](docs/v07/recheck.md)
- [Source attribution and transformation](data/references/v07/README.md)
- [Run and artifact provenance](results/v07-main/PROVENANCE.json)
- [Initial development](results/v07-development-r0/RESULTS.md) and [revised development](results/v07-development-r1/RESULTS.md)
- [Earlier ASB pilot](docs/asb-pilot-guide.md): 38 calls, all 24 decisions deferred; qualification failed and held-out collection was skipped

All new inference uses open Qwen weights and open-source local tools. Historical
GPT-4 response annotations are public research metadata; GPT-4 is not described as
open source. Original prompt/completion text and target-model weights are not
redistributed. See [third-party terms](THIRD_PARTY.md). Project code is MIT licensed.

The next empirical milestone, after authorization to resume, is development-stage
qualification followed by a separately frozen confirmation study. Its risk model and
assurance process still require prospective, held-out validation.
This release does not demonstrate autonomous sabotage, general reliable oversight,
acceptable deployment risk or reduced catastrophic risk.
