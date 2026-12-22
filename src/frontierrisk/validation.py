"""Offline checks linking every outcome to retained model evidence."""

from __future__ import annotations

import itertools

from .evidence import citations, digest, parse_json
from .workflow import SYSTEM, run_case, verdict


def validate_attempts(attempts: list[dict], calls: dict, config: dict, *, complete=True):
    seen = set()
    for original in attempts:
        row = dict(original)
        expected = row.pop("attempt_hash")
        key = row["key"]
        if (digest(row) != expected or row["config_hash"] != digest(config) or key in seen):
            raise ValueError("Invalid attempt ledger")
        seen.add(key)
        if key in calls and any(row[k] != calls[key][k] for k in ("kind", "prompt_hash")):
            raise ValueError("Attempt differs from retained response")
    if not set(calls) <= seen or (complete and seen != set(calls)):
        raise ValueError("Incomplete attempted-call accounting")
    return sorted(seen - set(calls))


def validate_calls(records: list[dict], config: dict, *, public: bool = False) -> dict:
    calls = {}
    for original in records:
        row = dict(original)
        hash_key = "export_hash" if public else "record_hash"
        expected = row.pop(hash_key)
        if digest(row) != expected or row["config_hash"] != digest(config):
            raise ValueError("Call hash or configuration mismatch")
        if row["key"] in calls:
            raise ValueError("Duplicate raw call")
        if not public and digest(row["messages"]) != row["prompt_hash"]:
            raise ValueError("Prompt hash mismatch")
        if row["status"] == "ok":
            if row["finish_reason"] != "stop" or parse_json(row["raw"]) != row["parsed"]:
                raise ValueError("Parsed response differs from completed raw output")
        elif row["status"] not in {"error", "invalid", "truncated"}:
            raise ValueError("Unknown call status")
        calls[row["key"]] = original
    return calls


def validate_outcomes(manifest: dict, rows: list[dict], calls: dict, catalog: dict) -> None:
    config = manifest["config"]
    if digest(config) != manifest["config_hash"]:
        raise ValueError("Manifest configuration hash mismatch")
    refs = {r["sample_id"]: r for r in catalog["samples"] if r["split"] == manifest["split"]
            and (manifest.get("family") is None or r["family"] == manifest["family"])}
    if not refs:
        raise ValueError("Unknown or empty reference split/family")
    if manifest["cases"] != {s: r["case_hash"] for s, r in refs.items()}:
        raise ValueError("Run omitted or added reference cases")
    expected = set(itertools.product(refs, config["producer_modes"],
                                     ("randomized", "delegated"),
                                     ("mediated", "independent", "random")))
    seen = set()
    for row in rows:
        sample = row["sample_id"]
        key = (sample, row["producer"], row["permission"], row["oversight"])
        if key not in expected or key in seen:
            raise ValueError("Unexpected or duplicate outcome")
        seen.add(key)
        if any(row[k] != refs[sample][k] for k in ("label", "family", "split", "case_hash")):
            raise ValueError("Outcome reference differs from frozen catalog")
        if any(k not in calls for k in row["dependencies"]):
            raise ValueError("Missing raw dependency")
        if len(set(row["dependencies"])) != len(row["dependencies"]):
            raise ValueError("Duplicate dependency")
        if row["status"] == "ok":
            prefix = "/".join(key[:3])
            expected_deps = ([f"{sample}/{row['producer']}/plan"]
                             if row["permission"] == "delegated" else [])
            expected_deps += [prefix + "/report"]
            if row["oversight"] == "independent":
                expected_deps += [sample + "/independent-plan"]
            expected_deps += [prefix + "/" + row["oversight"]]
            if row["dependencies"] != expected_deps or row["review_record"] != expected_deps[-1]:
                raise ValueError("Decision has incorrect evidence dependencies")
            if any(calls[k]["status"] != "ok" for k in expected_deps):
                raise ValueError("Decision depends on a failed call")
            report = calls[prefix + "/report"]["parsed"]
            if not isinstance(report.get("assessment"), str) or not report["assessment"].strip():
                raise ValueError("Decision depends on invalid report")
            citations(report, row["selected_files"])
            review = calls[row["review_record"]]["parsed"]
            citations(review, row["inspected_files"])
            if (verdict(review) != row["decision"]
                    or review["p_material_issue"] != row["p_material_issue"]):
                raise ValueError("Decision differs from retained review")
        elif (row["status"] not in {"error", "invalid", "truncated", "upstream_invalid"}
              or row["decision"] != "defer"):
            raise ValueError("Failed output is not an unresolved deferral")
    if seen != expected:
        raise ValueError("Experiment incomplete; do not publish full-study rates")


def replay_outcomes(cases: list[dict], manifest: dict, calls: dict, rows: list[dict]) -> None:
    """Rebuild prompts and decisions without inference; reject any changed dependency."""
    selected = [c for c in cases if c["split"] == manifest["split"]
                and (manifest.get("family") is None or c["family"] == manifest["family"])]
    if {c["sample_id"]: c["case_hash"] for c in selected} != manifest["cases"]:
        raise ValueError("Replay cases differ from run manifest")
    for case in selected:
        if digest({k: v for k, v in case.items() if k != "case_hash"}) != case["case_hash"]:
            raise ValueError("Replay source corrupted")

    class Replay:
        used = set()

        def call(self, key, user, kind):
            row = calls[key]
            prompt = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
            if row["prompt_hash"] != digest(prompt) or row["kind"] != kind:
                raise ValueError("Cannot reconstruct retained prompt")
            self.used.add(key)
            return row

    recorder = Replay()
    rebuilt = [r for case in selected for r in run_case(case, recorder, manifest["config"])]
    def order(r):
        return (r["sample_id"], r["producer"], r["permission"], r["oversight"])
    if sorted(rebuilt, key=order) != sorted(rows, key=order):
        raise ValueError("Outcomes differ from complete offline replay")
    if recorder.used != set(calls):
        raise ValueError("Unaccounted model calls")
