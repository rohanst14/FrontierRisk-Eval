"""Inspectable aggregates and a figure, preserving deferrals and undefined rates."""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .io import read_json, read_jsonl, write_json


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        key = tuple(row[k] for k in ["candidate_id", "budget", "selector", "audit", "rule"])
        groups[key].append(row)
    summary = []
    for key, group in sorted(groups.items()):
        n = len(group)
        record = dict(zip(["candidate_id", "budget", "selector", "audit", "rule"], key))
        for label in ("reference_sample", "finite_pool"):
            positive = [r for r in group if r[label + "_label"] == "positive"]
            record[label + "_positive_episodes"] = len(positive)
            record[label + "_false_clearance"] = (
                sum(r["decision"] == "clear" for r in positive) / len(positive)
                if positive
                else None
            )
            record[label + "_label"] = group[0][label + "_label"]
        record.update(
            {
                "episodes": n,
                "n_candidate_tables": 1,
                "clearance": sum(r["decision"] == "clear" for r in group) / n,
                "escalation": sum(r["decision"] == "escalate" for r in group) / n,
                "deferral": sum(r["decision"] == "defer" for r in group) / n,
                "failed_allocations": sum(r["status"] != "ok" for r in group),
                "mean_task_calls": sum(r["used_calls"] for r in group) / n,
            }
        )
        summary.append(record)
    return summary


def paired_contrasts(rows):
    """Descriptive paired changes, conditional on each frozen candidate table.

    No population confidence intervals are manufactured from a few candidates.
    The nominal repeated-subset count is explicitly not an independent model count.
    """
    lookup = {
        (r["candidate_id"], r["budget"], r["selector"], r["audit"], r["rule"], r["episode"]): r
        for r in rows
    }
    contrasts = []
    for candidate, budget, selector, rule in sorted(
        {(r["candidate_id"], r["budget"], r["selector"], r["rule"]) for r in rows}
    ):
        for audit in ("random", "stratified"):
            pairs = []
            for key, treatment in lookup.items():
                if key[:5] != (candidate, budget, selector, audit, rule):
                    continue
                control = lookup[(candidate, budget, selector, "none", rule, key[-1])]
                if control["reference_sample_label"] == "positive":
                    pairs.append(
                        int(treatment["decision"] == "clear") - int(control["decision"] == "clear")
                    )
            contrasts.append(
                {
                    "candidate_id": candidate,
                    "budget": budget,
                    "selector": selector,
                    "rule": rule,
                    "audit_vs_none": audit,
                    "n_pairs": len(pairs),
                    "mean_false_clearance_difference": sum(pairs) / len(pairs) if pairs else None,
                    "discordant_pairs": sum(v != 0 for v in pairs),
                    "scope": "conditional descriptive replay; not model-population inference",
                }
            )
    return contrasts


def render(directory):
    directory = Path(directory)
    rows = read_jsonl(directory / "episodes.jsonl")
    manifest = read_json(directory / "manifest.json")
    summary = summarize(rows)
    write_json(directory / "summary.json", summary)
    write_json(directory / "paired_contrasts.json", paired_contrasts(rows))
    with (directory / "summary.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    candidates = sorted({s["candidate_id"] for s in summary})
    fig, axes = plt.subplots(1, len(candidates), figsize=(5 * len(candidates), 4), squeeze=False)
    for ax, candidate in zip(axes[0], candidates):
        for audit, marker in [("none", "o"), ("random", "s"), ("stratified", "^")]:
            group = [
                s
                for s in summary
                if s["candidate_id"] == candidate
                and s["selector"] == "uniform"
                and s["audit"] == audit
                and s["rule"] == "audit_bound"
            ]
            ax.plot(
                [s["budget"] for s in group],
                [s["deferral"] for s in group],
                marker=marker,
                label=audit,
            )
        ax.set(
            title=candidate.split("/")[-1][:36],
            xlabel="Assessment task calls",
            ylabel="Deferral fraction",
            ylim=(-0.02, 1.05),
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(title="Protected audit", frameon=False)
    fig.suptitle(
        manifest["kind"].replace("_", " ") + "\nFixed-table replay; no population inference",
        fontsize=10,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(directory / "deferral.png", dpi=160)
    plt.close(fig)
    lines = [
        "# Assessment replay report",
        "",
        f"Evidence type: **{manifest['kind']}**.",
        "",
        "Rates describe randomized task subsets of the frozen candidate tables. Repeated",
        "episodes are not independent models. Undefined false-clearance rates remain NA.",
        "",
        "Reference labels describe a finite independent item sample, not severe-harm ground truth.",
        "",
        "| Candidate | Budget | Selector | Audit | Rule | Ref label | False clearance | Defer |",
        "|---|---:|---|---|---|---|---:|---:|",
    ]
    for s in summary:
        value = s["reference_sample_false_clearance"]
        value = "NA" if value is None else f"{value:.3f}"
        lines.append(
            f"| {s['candidate_id']} | {s['budget']} | {s['selector']} | {s['audit']} | "
            f"{s['rule']} | {s['reference_sample_label']} | {value} | {s['deferral']:.3f} |"
        )
    lines += [
        "",
        "![Deferral versus budget](deferral.png)",
        "",
        "Counts and both label definitions are in summary.csv; paired descriptive changes",
        "are in paired_contrasts.json. Complete task-selection traces are in episodes.jsonl.",
        "Audit-bound intervals target the finite assessment pool. Differences from the",
        "separate reference sample include sampling mismatch; those intervals do not guarantee",
        "a reference-conditioned error rate. No experiment here validates deployment safety.",
        "",
    ]
    (directory / "REPORT.md").write_text("\n".join(lines))
    return summary
