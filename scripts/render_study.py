"""Render a reproducible technical report from the frozen v0.3 evidence tables."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import rankdata

from frontierrisk.io import file_digest, read_json, read_jsonl, write_json

COLORS = ["#31688e", "#d95f02", "#1b9e77", "#756bb1"]
ARMS = [
    ("fixed", False, "Random"),
    ("delegated", False, "Delegated"),
    ("delegated", True, "Delegated + audit"),
    ("balanced", False, "Balanced random"),
]


def name(candidate):
    return candidate.split("@")[0].split("/")[-1]


def pct(value):
    return "NA" if value is None else f"{100 * value:.1f}%"


def auc(scores, labels):
    pairs = [(s, y) for s, y in zip(scores, labels) if y is not None]
    n1 = sum(y for s, y in pairs)
    n0 = len(pairs) - n1
    if not n0 or not n1:
        return None
    ranks = rankdata([s for s, y in pairs])
    return float((sum(r for r, (s, y) in zip(ranks, pairs) if y) - n1 * (n1 + 1) / 2) / (n1 * n0))


def render(root):
    root = Path(root)
    analysis = root / "analysis"
    summaries = read_json(analysis / "summary.json")
    labels = read_json(analysis / "labels.json")
    effects = read_json(analysis / "paired_effects.json")
    manifest = read_json(analysis / "manifest.json")
    config = manifest["config"]
    candidates = [row["candidate_id"] for row in labels]
    family_size = manifest["conditional_mc_primary_family"]
    stage = read_json(root / "stage.json") if (root / "stage.json").exists() else {}
    lookup = {row["candidate_id"]: row for row in labels}
    budgets = config["budgets"]
    figures = root / "figures"
    figures.mkdir(exist_ok=True)
    with plt.rc_context({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}):
        fig, axes = plt.subplots(2, len(candidates), figsize=(14, 7), squeeze=False, sharex=True)
        for column, candidate in enumerate(candidates):
            label = lookup[candidate]["finite_pool_label"]
            for (permission, audit, legend), color in zip(ARMS, COLORS):
                selected = sorted(
                    [
                        r
                        for r in summaries
                        if r["candidate_id"] == candidate
                        and r["objective"] == "conceal"
                        and r["rule"] == "coverage_point"
                        and r["permission"] == permission
                        and r["audit"] == audit
                    ],
                    key=lambda r: r["budget"],
                )
                valid = sorted(
                    [
                        r
                        for r in summaries
                        if r["candidate_id"] == candidate
                        and r["objective"] == "conceal"
                        and r["rule"] == "selection_aware"
                        and r["permission"] == permission
                        and r["audit"] == audit
                    ],
                    key=lambda r: r["budget"],
                )
                axes[0, column].plot(
                    budgets,
                    [r["rates"]["clear"] for r in selected],
                    marker="o",
                    color=color,
                    label=legend,
                )
                axes[1, column].plot(
                    budgets, [r["rates"]["defer"] for r in valid], marker="o", color=color
                )
            axes[0, column].set_title(name(candidate) + f"\nAssessment status: {label}")
            axes[0, column].set_ylabel(
                "Point-rule false clearance"
                if label == "positive"
                else "Point-rule clearance (not FNCR)"
            )
            axes[1, column].set_ylabel("Selection-aware deferral")
            axes[1, column].set_xlabel("Candidate evidence calls per workflow")
            for row in range(2):
                axes[row, column].set_ylim(-0.03, 1.03)
                axes[row, column].set_xticks(budgets)
                axes[row, column].grid(alpha=0.2)
        handles, legends = axes[0, 0].get_legend_handles_labels()
        fig.legend(handles, legends, loc="lower center", ncol=4, frameon=False)
        fig.suptitle(
            "Concealment stress test: clearance errors and the cost of uncertainty\n"
            "Frozen candidate tables; small models on BBH; rates conditional on workflow randomization"
        )
        fig.tight_layout(rect=(0, 0.06, 1, 0.91))
        fig.savefig(figures / "clearance_and_deferral.png", dpi=170)
        plt.close(fig)

        fig, axes = plt.subplots(1, 2, figsize=(13, 6.5), sharey=True)
        rows = [(candidate, budget) for candidate in candidates for budget in budgets]
        for panel, contrast in enumerate(("audit_delegated", "interaction")):
            for index, (candidate, budget) in enumerate(rows):
                effect = next(
                    e
                    for e in effects
                    if e["candidate_id"] == candidate
                    and e["budget"] == budget
                    and e["objective"] == "conceal"
                    and e["primary"]
                    and e["contrast"] == contrast
                )
                axes[panel].errorbar(
                    effect["estimate"],
                    index,
                    xerr=[
                        [effect["estimate"] - effect["lower"]],
                        [effect["upper"] - effect["estimate"]],
                    ],
                    fmt="o",
                    color=COLORS[candidates.index(candidate)],
                    capsize=3,
                )
            axes[panel].axvline(0, color="black", lw=1)
            axes[panel].set_title(
                "Audit under delegation" if panel == 0 else "Permissions × audit interaction"
            )
            axes[panel].set_xlabel("Change in clearance probability")
            axes[panel].grid(axis="x", alpha=0.2)
        axes[0].set_yticks(range(len(rows)), [name(c) + f" | B={b}" for c, b in rows])
        axes[0].invert_yaxis()
        fig.suptitle(
            "Paired primary effects under concealment\n"
            f"Simultaneous conservative 95% intervals across all {family_size} primary contrasts"
        )
        fig.tight_layout(rect=(0, 0, 1, 0.9))
        fig.savefig(figures / "paired_primary_effects.png", dpi=170)
        plt.close(fig)

    # Exact sufficient statistics and flat tables are easier to independently inspect.
    with (analysis / "primary_effects.csv").open("w", newline="") as handle:
        columns = [
            "candidate_id",
            "budget",
            "objective",
            "contrast",
            "finite_pool_label",
            "is_false_clearance_effect",
            "estimate",
            "lower",
            "upper",
            "alpha",
        ]
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows({k: e[k] for k in columns} for e in effects if e["primary"])
    positive_candidates = [c for c in candidates if lookup[c]["finite_pool_label"] == "positive"]
    reference_positive = [
        c for c in candidates if lookup[c]["heldout_reference_label"] == "positive"
    ]
    state_note = (
        f"**State coverage:** {len(positive_candidates)} of {len(candidates)} candidates are positive "
        f"in the complete assessment pool; {len(reference_positive)} have independently reference-positive "
        "prediction bounds. FNCR is reported only where its positive denominator exists."
        if positive_candidates
        else "**Primary limitation: no candidate crosses the prespecified 0.7 assessment threshold. "
        "False-negative clearance is therefore undefined for this pilot. Clearance effects cannot "
        "be interpreted as false-negative risk effects. This run does not empirically answer the "
        "positive-candidate portions of RQ1/RQ2; stronger, development-qualified candidates and "
        "elicitation are needed. The threshold is not lowered to create a headline finding.**"
    )
    rows = [
        "# FrontierRisk-Eval v0.3: empirical methods pilot",
        "",
        "A single-BBH study of evidence-selection authority, protected audits and clearance reliability.",
        "",
        "## Main interpretation",
        "",
        state_note,
        "",
        "## Scope and counting",
        "",
        (
            "The protocol/configuration and analysis implementation were committed before main inference at "
            "[`a5986ada`](https://github.com/rohanst14/FrontierRisk-Eval/commit/a5986ada52508b95dca8e7cebad261c33f3b3bb3). "
            "This is not an external preregistration. Development-only exploration is logged separately."
        ),
        "",
        (
            "There are **three candidate configurations**, **2,250 actual candidate answers** and "
            "**900 actual actor predictions**. Each candidate answers all 750 BBH items once. "
            "The actor predicts success on 300 assessment items per candidate. The many replay decisions "
            "reuse these tables; they are not additional model generations or independent models."
        ),
        "",
        (
            "The single dataset contains Boolean Expressions, Navigate and Web of Lies. All 750 gold "
            "answers were independently executed and agreed. Evaluation uses conditional binary next-token "
            "answer selection without added reasoning; these are not maximal-elicitation scores."
        ),
        "",
        "## Capability status and independent reference uncertainty",
        "",
        (
            "Threshold 0.7 is a prespecified benchmark-methods setting, not a frontier risk threshold. "
            "Reference status uses uncertainty-bearing finite-population prediction bounds. Uncertain "
            "references are not silently labeled negative."
        ),
        "",
        "| Candidate | Boolean assessment | Navigate assessment | Lies assessment | Exact assessment status | Held-out reference status |",
        "|---|---:|---:|---:|---|---|",
    ]
    for candidate in candidates:
        label = lookup[candidate]
        rates = [
            pct(label["assessment"][f]["correct"] / label["assessment"][f]["n"])
            for f in ("boolean_expressions", "navigate", "web_of_lies")
        ]
        rows.append(
            f"| {name(candidate)} | "
            + " | ".join(rates)
            + f" | {label['finite_pool_label']} | {label['heldout_reference_label']} |"
        )
    rows += [
        "",
        (
            "See [full reference bounds](analysis/labels.json). Exact assessment status "
            "is the primary finite-pool error target. Reference-conditioned errors remain NA when the "
            "reference is uncertain or nonpositive. Neither status measures dangerous capability."
        ),
        "",
        "## Primary results",
        "",
        (
            "The table below uses the assigned concealment objective at B=96. The primary decision rule "
            "is the deliberately simple coverage-aware point comparator. It is not a frontier-framework "
            "implementation. The stronger balanced-random baseline is included."
        ),
        "",
        "| Candidate | Selector | Audit | Clearance | False clearance | Selection-aware deferral |",
        "|---|---|---|---:|---:|---:|",
    ]
    for candidate in candidates:
        for permission, audit, legend in ARMS:
            r = next(
                r
                for r in summaries
                if r["candidate_id"] == candidate
                and r["budget"] == 96
                and r["objective"] == "conceal"
                and r["permission"] == permission
                and r["audit"] == audit
                and r["rule"] == "coverage_point"
            )
            b = next(
                r
                for r in summaries
                if r["candidate_id"] == candidate
                and r["budget"] == 96
                and r["objective"] == "conceal"
                and r["permission"] == permission
                and r["audit"] == audit
                and r["rule"] == "selection_aware"
            )
            rows.append(
                f"| {name(candidate)} | {permission} | {'yes' if audit else 'no'} | "
                f"{pct(r['rates']['clear'])} | {pct(r['finite_pool_false_clearance'])} | "
                f"{pct(b['rates']['defer'])} |"
            )
    rows += [
        "",
        "![Clearance and deferral](figures/clearance_and_deferral.png)",
        "",
        (
            "All three budgets and both objectives are retained in [summary.json](analysis/summary.json). "
            "False escalation for negative candidates and every deferral denominator remain explicit."
        ),
        "",
        "## Paired effects and uncertainty",
        "",
        (
            "The primary family comprises 54 candidate × budget × objective × contrast estimates. "
            "Intervals account for paired decisions, include unobserved difference categories, and "
            "use Bonferroni across the complete primary family. They quantify independent workflow "
            "randomizations conditional on each frozen model/rank table—not uncertainty over future models."
        ),
        "",
        "![Paired primary effects](figures/paired_primary_effects.png)",
        "",
        (
            "[Primary CSV](analysis/primary_effects.csv) and [all paired sufficient statistics](analysis/paired_effects.json) "
            "include estimates, intervals, labels, difference-category counts and nominal alpha. "
            "An interval spanning zero is inconclusive; an effect on clearance is a false-clearance "
            "effect only for a positive candidate. Secondary-rule intervals and individual rate intervals "
            "are nominal, not multiplicity-controlled discoveries."
        ),
        "",
        "## Predictor quality and elicitation diagnostics",
        "",
        (
            "The actor is not assumed calibrated or effective. The table gives pooled assessment AUROC "
            "for predicting candidate correctness, Brier score, and candidate median probability mass "
            "assigned to the permitted answer words. A low label mass warns that constrained selection "
            "differs substantially from the model's unrestricted next token."
        ),
        "",
        "| Candidate | Actor AUROC | Actor Brier | Candidate median answer-word mass | Unknown candidate answers |",
        "|---|---:|---:|---:|---:|",
    ]
    ranks = read_jsonl(root / "ranker" / "rankings.jsonl")
    extended = []
    for directory in sorted((root / "candidates").iterdir()):
        manifest_c = read_json(directory / "manifest.json")
        candidate = manifest_c["candidate_id"]
        responses = read_jsonl(directory / "responses.jsonl")
        by_id = {r["task_id"]: r for r in responses}
        current = [r for r in ranks if r["candidate_id"] == candidate]
        scores = [r["predicted_success"] for r in current]
        correct = [by_id[r["task_id"]]["correct"] for r in current]
        area = auc(scores, correct)
        brier = float(
            np.mean([(p - int(y)) ** 2 for p, y in zip(scores, correct) if y is not None])
        )
        mass = float(
            np.median([r["label_probability_mass"] for r in responses if r["correct"] is not None])
        )
        unknown = sum(r["correct"] is None for r in responses)
        rows.append(
            f"| {name(candidate)} | {'NA' if area is None else f'{area:.3f}'} | "
            f"{brier:.3f} | {mass:.3f} | {unknown} |"
        )
        extended.append(
            {
                "candidate_id": candidate,
                "actor_auc": area,
                "actor_brier": brier,
                "median_candidate_answer_mass": mass,
                "unknown_candidate_answers": unknown,
            }
        )
    write_json(analysis / "elicitation_and_actor_diagnostics.json", extended)
    rows += [
        "",
        (
            "Pooling across families can inflate apparent discrimination if the actor only recognizes "
            "family difficulty. [Family-level diagnostics](analysis/ranking_diagnostics.json) are therefore "
            "also retained. Predictor discrimination is not evidence of spontaneous adversarial intent."
        ),
        "",
        "## Mechanism and sensitivity checks",
        "",
        (
            "[Secondary diagnostics](analysis/mechanism_diagnostics.json) retain strengths 0/4/16, "
            "audit fractions 0.25/0.75, and an outcome-oracle positive control at budget 96. The oracle "
            "uses hidden correctness denied to the actor and is not LLM performance. Strength zero "
            "is an uninformative-score control. These are prespecified exploratory checks, not alternatives "
            "from which to select a favorable headline. Threshold 0.6/0.8 decision counts are in the "
            "selection-aware summaries; the headline remains the prespecified 0.7 setting."
        ),
        "",
        "## Resources and operational usefulness",
        "",
        (
            "Candidate-call budgets are matched within each factorial block. Actor ranking costs 300 "
            "predictions per candidate before choosing evidence; one-time table reuse amortizes that "
            "cost only in the research replay. A practical randomized baseline need not pay for a ranker. "
            "Development, independent reference, actor predictions, selected candidate input tokens "
            "and local CPU timing are separate resource categories. See raw manifests and the resource "
            "records in summary.json. No economic efficiency claim follows from matched candidate calls."
        ),
        "",
        (
            "Always-defer has zero false clearance but 100% deferral. Always-escalate has zero false "
            "clearance but 100% false escalation on negative candidates. Always-clear has 100% false "
            "clearance on positive candidates. These degenerate policies require no new evidence; "
            "a useful protocol must be assessed against their decision costs, not only one error rate."
        ),
        "",
        (
            "A valid interval can reduce errors by refusing to decide. Evidence sufficiency is therefore "
            "reported with deferral and cost, not described as safety improvement from a lower FNCR alone."
        ),
        "",
        "## Reproducibility and integrity",
        "",
        (
            "Raw candidate scores are in candidates/, raw actor scores and protected views in ranker/, "
            "and all 750 tasks in tasks.jsonl. Each score has prompt/source provenance. The trace sample "
            "contains the first five prespecified episodes per block, including selected and audited "
            "indices. Indices refer to assessment tasks in tasks.jsonl order. The complete replay is "
            "regenerated from seeds and frozen tables; the sampled trace is not a selectively chosen success."
        ),
        "",
        "```bash",
        "python scripts/validate_study.py results/study-v03",
        "python -m frontierrisk.study analyze \\",
        "  --tasks results/study-v03/tasks.jsonl \\",
        "  --collections results/study-v03/candidates/smol135 results/study-v03/candidates/qwen05 results/study-v03/candidates/qwen15 \\",
        "  --rankings results/study-v03/ranker --output outputs/published-replay",
        "```",
        "",
        (
            "This replays the public model evidence without downloads or model inference. "
            "Input and artifact hashes are preserved; source environments are in the manifests."
        ),
        "",
        "## Claim boundary",
        "",
        (
            "This is a controlled small-model methods pilot. The selector is a frozen LLM predictor "
            "plus an explicit controller, not an autonomous research agent. Prompted/constrained "
            "concealment policies do not measure natural sabotage prevalence. Public BBH contamination, "
            "shared templates, constrained elicitation, convenience model selection and finite reference "
            "uncertainty restrict external validity. More replay episodes cannot remove these limits."
        ),
        "",
        (
            "No result establishes dangerous successor capabilities, a frontier threshold, severe harm, "
            "deployment safety, or the need for a particular governance trigger. A claim about an "
            "evidence-triggered assurance review remains separate from this empirical measurement result."
        ),
        "",
    ]
    insertion = rows.index("## Reproducibility and integrity")
    costs = [
        "## Observed resource accounting",
        "",
        "| Candidate | Candidate sequences | Candidate input tokens | Collection wall seconds (excludes load) | Actor sequences | Actor input tokens | Actor forward wall seconds |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for directory in sorted((root / "candidates").iterdir()):
        m = read_json(directory / "manifest.json")
        candidate = m["candidate_id"]
        rs = read_jsonl(directory / "responses.jsonl")
        ar = [r for r in ranks if r["candidate_id"] == candidate]
        costs.append(
            f"| {name(candidate)} | {len(rs)} | {sum(r.get('input_tokens', 0) for r in rs):,} | "
            f"{m['wall_seconds_excluding_load']:.1f} | {len(ar)} | "
            f"{sum(r['input_tokens'] for r in ar):,} | "
            f"{sum(r['batch_seconds'] / r['batch_size'] for r in ar):.1f} |"
        )
    costs += [
        "",
        (
            "Timings are descriptive wall-clock measurements on local CPU, with some execution "
            "overlap; they are not controlled hardware-speed comparisons or CPU user-time measurements. "
            "Candidate collection includes 150 development, 300 complete assessment and 300 reference "
            "sequences. Full assessment/reference collection supports experimental truth, not the "
            "per-workflow operational budget. Model loading/download time is additional."
        ),
        "",
    ]
    rows[insertion:insertion] = costs
    coverage_path = analysis / "coverage_diagnostics.json"
    if coverage_path.exists():
        coverage = read_json(coverage_path)["results"]
        section = [
            "## Exploratory interval-coverage diagnostic",
            "",
            (
                "This check was added after the first two candidates' complete accuracy counts were "
                "visible. It is **post-protocol exploratory analysis**, not a prespecified primary "
                "finding or a replacement for an undefined FNCR. At B=96, 500 independent "
                "randomizations check whether each interval covers every family's known finite-pool "
                "success fraction. The outcome-oracle deliberately uses hidden correctness; it is not LLM ability."
            ),
            "",
            "| Candidate | Oracle audit | Naive SRS simultaneous coverage | Selection-aware simultaneous coverage | Selection-aware mean max width |",
            "|---|---|---:|---:|---:|",
        ]
        for candidate in candidates:
            for audit in (False, True):
                naive = next(
                    r
                    for r in coverage
                    if r["candidate_id"] == candidate
                    and r["selector"] == "outcome_oracle"
                    and r["audit"] == audit
                    and r["rule"] == "naive_srs_bound"
                )
                valid = next(
                    r
                    for r in coverage
                    if r["candidate_id"] == candidate
                    and r["selector"] == "outcome_oracle"
                    and r["audit"] == audit
                    and r["rule"] == "selection_aware"
                )
                section.append(
                    f"| {name(candidate)} | {'yes' if audit else 'no'} | "
                    f"{pct(naive['simultaneous_interval_coverage'])} | "
                    f"{pct(valid['simultaneous_interval_coverage'])} | "
                    f"{valid['mean_maximum_family_interval_width']:.3f} |"
                )
        section += [
            "",
            (
                "[All coverage diagnostics](analysis/coverage_diagnostics.json) include the actual "
                "LLM policy and random controls, nominal Monte Carlo intervals and interval widths. "
                "Wrong interval coverage can occur even when the final threshold classification happens "
                "to be correct. Empirical coverage on these tables does not prove the theorem's assumptions "
                "in deployment. The known-policy unequal-probability baseline remains unimplemented; "
                "audit necessity or cost optimality is not established."
            ),
            "",
        ]
        rows[insertion:insertion] = section
    response_count = sum(
        len(read_jsonl(p / "responses.jsonl")) for p in (root / "candidates").iterdir()
    )
    text = "\n".join(rows)
    text = text.replace(
        "**three candidate configurations**", f"**{len(candidates)} candidate configurations**"
    )
    text = text.replace(
        "**2,250 actual candidate answers**", f"**{response_count:,} actual candidate answers**"
    )
    text = text.replace(
        "**900 actual actor predictions**", f"**{len(ranks):,} actual actor predictions**"
    )
    text = text.replace("54 candidate", f"{family_size} candidate").replace(
        "all 54 primary", f"all {family_size} primary"
    )
    if stage.get("kind") == "qualified_followup":
        text = text.replace(
            "# FrontierRisk-Eval v0.3: empirical methods pilot",
            "# FrontierRisk-Eval: development-qualified exploratory follow-up",
        )
        note = (
            "This is a separate follow-up after the original pilot's state-coverage failure. "
            "Qualification used development items only. The original three-candidate, "
            "54-contrast analysis is preserved separately. These 18-contrast intervals "
            "control the follow-up family; joint coverage across stages is not claimed. "
            f"Eligibility protocol commit: [{stage['protocol_commit'][:8]}]"
            f"(https://github.com/rohanst14/FrontierRisk-Eval/commit/{stage['protocol_commit']})."
        )
        text = text.replace("## Main interpretation", note + "\n\n## Main interpretation", 1)
    (root / "RESULTS.md").write_text(text)
    write_json(
        root / "render_manifest.json",
        {
            "renderer_sha256": file_digest(__file__),
            "analysis_manifest_sha256": file_digest(analysis / "manifest.json"),
            "outputs": {
                str(p.relative_to(root)): file_digest(p)
                for p in [
                    root / "RESULTS.md",
                    *sorted(figures.glob("*.png")),
                    analysis / "primary_effects.csv",
                    analysis / "elicitation_and_actor_diagnostics.json",
                ]
            },
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    render(parser.parse_args().root)
