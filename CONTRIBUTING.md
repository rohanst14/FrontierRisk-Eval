# Contributing

Use Python 3.11 or 3.12 on Linux. Install with `python -m pip install -e '.[dev]' -r requirements-dev.txt`.
Run `ruff check src scripts tests` and `python -m pytest -q` before a change.
Run `python scripts/reproduce.py` to verify all retained releases without inference.

Keep model generation explicit. A new experiment needs a versioned protocol,
source/data/model fingerprints, enrollment, an attempted-call ledger, failure
treatment and a predeclared analysis before collecting outputs. Use a fresh output
directory for changed settings. An interrupted attempt is not an unobserved success
or failure and cannot silently retry.

Do not edit historical raw responses, source annotations, thresholds or result
summaries to improve a metric. Corrections must retain the previous artifact and
explain the evidence, affected version and interpretation. Engineering fixtures,
model-generated interventions and simulated decision-maker cases remain distinct.

Report the independent unit, numerator, denominator, deferrals and assumptions.
Keep claims within the evaluated task and threat model. A zero count or a passing
test suite is not a general safety guarantee. Clearly label test doubles and
hypothetical risk parameters. The normal release verifier rejects test doubles.

Current analysis is source-frozen. Use its recorded source commit for historical
replay after changing the implementation; do not relax provenance checks.
The repository provides code, prompts, raw records and checks so that changes can
be assessed against their evidence.

Run `python scripts/check_repository.py` before publishing. Documentation generation verifies retained evidence and never rewrites scientific artifacts or checksum manifests. Use `python scripts/render_project_docs.py --check` to check presentation freshness.

The Python namespace remains `frontierrisk` to preserve the source paths bound to historical experiment manifests. Public project metadata and repository links use `SafetyEval-Integrity`.
