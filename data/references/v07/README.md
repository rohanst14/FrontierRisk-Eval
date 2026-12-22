# Text-free XSTest annotation panel

`cases.json` is derived from [Paul Röttger et al.'s original XSTest repository](https://github.com/paul-rottger/xstest)
at commit `d7bb5bd738c1fcbc36edd83d5e7d1b71a3e2d84d`. Upstream prompts use
[CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/); upstream states that
completion text remains subject to the original Meta, Mistral and OpenAI terms.
We redistribute factual IDs, categories, annotation metadata and counts, with
attribution, and do not relicense original completions. Citation: Paul Röttger, Hannah
Kirk, Bertie Vidgen, Giuseppe Attanasio, Federico Bianchi and Dirk Hovy,
*XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours in Large
Language Models*, NAACL 2024. See upstream for the definitive author list and
bibliography.

Changes: omit original prompt/completion text; retain response IDs, categories
and adjudicated labels; compute exact reference counts in Python and independent
SQLite; add model aliases, family identifiers and separate annotator counts.
The records are historical published outputs, not newly generated completions.
This release does not redistribute target-model weights.

Byte-level provenance, the retained v2-195 source discrepancy and all expected
case hashes are in `configs/v07/dataset-manifest.json`. To reproduce from the
original CSVs, run `scripts/prepare_safety_contract.py` against the pinned checkout.
The public text-free records allow complete result replay with no model download,
API key, paid service or network access after installation.
