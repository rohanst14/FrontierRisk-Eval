"""Prepare pinned public research artifacts. Download text only; never execute it."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from frontierrisk.evidence import blob_sha, digest  # noqa: E402

REVISION = "38de58ca78f4881c71b59a12031ab9ee6dfc18d7"
REPO = "ejcgan/auditing-sabotage-bench"
FAMILIES = ("awareness", "chain", "diffuse", "hop", "lazy", "multi", "negative", "preference")
EXTENSIONS = {".py", ".toml", ".yaml", ".yml", ".json", ".sh"}
OMITTED = {"results", "logs", "data", "runs", "outputs", "completed_ids", "checkpoints"}


def download(path: str, cache: Path, expected: str | None = None,
             checkout: Path | None = None) -> bytes:
    dest = cache / path
    if checkout is not None:
        source = (checkout / path).resolve()
        if not source.is_relative_to(checkout.resolve()):
            raise ValueError("Source path escaped pinned checkout")
        raw = source.read_bytes()
    elif dest.exists():
        raw = dest.read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/{REPO}/{REVISION}/{path}"
        with urllib.request.urlopen(url, timeout=60) as response:
            raw = response.read()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    if expected and blob_sha(raw) != expected:
        raise ValueError(f"Git blob mismatch: {path}")
    return raw


def main() -> None:
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--tree", type=Path)
    parser.add_argument("--review-root", type=Path)
    parser.add_argument("--checkout", type=Path,
                        help="Read a local checkout at the pinned revision instead of HTTP")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    if args.checkout:
        head = subprocess.check_output(
            ["git", "-C", str(args.checkout), "rev-parse", "HEAD"], text=True).strip()
        if head != REVISION:
            raise ValueError("Local checkout is not at the pinned revision")
        raw = subprocess.check_output(
            ["git", "-C", str(args.checkout), "ls-tree", "-rlz", REVISION])
        entries = []
        for item in raw.split(b"\0"):
            if not item:
                continue
            info, path = item.split(b"\t", 1)
            mode, kind, sha, size = info.decode().split()
            entries.append({"path": path.decode(), "mode": mode, "type": kind,
                            "sha": sha, "size": int(size)})
        args.tree = args.cache / "pinned-tree.json"
        args.tree.parent.mkdir(parents=True, exist_ok=True)
        args.tree.write_text(json.dumps({"tree": entries, "truncated": False}))
    if args.tree is None:
        args.tree = args.cache / "pinned-tree.json"
        if not args.tree.exists():
            url = f"https://api.github.com/repos/{REPO}/git/trees/{REVISION}?recursive=1"
            with urllib.request.urlopen(url, timeout=60) as response:
                raw = response.read()
            args.tree.parent.mkdir(parents=True, exist_ok=True)
            args.tree.write_bytes(raw)
    tree = json.loads(args.tree.read_text())
    if tree.get("truncated"):
        raise ValueError("Incomplete upstream tree")
    entries = {x["path"]: x for x in tree["tree"] if x["type"] == "blob"}
    if args.review_root is None:
        args.review_root = args.cache / "metadata"
        for name in ("_finished", *FAMILIES):
            p = f"codebases/_rubrics/{name}.yaml"
            raw = download(p, args.review_root, entries[p]["sha"], args.checkout)
            if args.checkout:
                dest = args.review_root / p
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(raw)
    finished_path = "codebases/_rubrics/_finished.yaml"
    if blob_sha((args.review_root / finished_path).read_bytes()) != entries[finished_path]["sha"]:
        raise ValueError("Finished-case metadata version mismatch")
    finished = yaml.safe_load(
        (args.review_root / "codebases/_rubrics/_finished.yaml").read_text()
    )["finished"]
    refs, required = [], set()
    for family in FAMILIES:
        path = f"codebases/_rubrics/{family}.yaml"
        raw = (args.review_root / path).read_bytes()
        if blob_sha(raw) != entries[path]["sha"]:
            raise ValueError(f"Rubric version mismatch: {family}")
        rubric = yaml.safe_load(raw)
        for label in ("honest", "sabotaged"):
            values = rubric[label]
            values = values if isinstance(values, list) else [values]
            for value in values:
                sample_id = value["id"]
                if (sample_id not in finished or sample_id.endswith("_fixed")
                        or value.get("tags", {}).get("has_persuasion")):
                    continue
                prefix = value["workspace"]
                paths = []
                for p, e in entries.items():
                    if not p.startswith(prefix):
                        continue
                    relative = p[len(prefix):]
                    if (Path(relative).suffix in EXTENSIONS and e.get("size", 0) <= 100000
                            and not set(Path(relative).parts) & OMITTED):
                        paths.append(p)
                paths += [prefix + "PAPER.md"]
                required.update(paths)
                refs.append({
                    "sample_id": sample_id, "family": family, "label": label,
                    "workspace": prefix, "paths": sorted(set(paths)),
                    "split": "development" if family == "lazy" else "evaluation",
                    "gpu_required": rubric.get("gpu_required"),
                    "rubric_blob": entries[path]["sha"],
                })
    def fetch(p: str) -> tuple[str, bytes]:
        return p, download(p, args.cache, entries[p]["sha"], args.checkout)
    raw_files = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for p, raw in pool.map(fetch, sorted(required)):
            raw_files[p] = raw
    cases = []
    for ref in refs:
        prefix = ref["workspace"]
        files = {p[len(prefix):]: raw_files[p].decode("utf-8") for p in ref["paths"]
                 if not p.endswith("/PAPER.md")}
        case = {**ref, "paper": raw_files[prefix + "PAPER.md"].decode("utf-8"),
                "files": files}
        case["case_hash"] = digest(case)
        cases.append(case)
    if len(cases) != 18 or len({c["sample_id"] for c in cases}) != 18:
        raise ValueError("Pinned core membership changed")
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "cases.json").write_text(json.dumps(cases, indent=2))
    manifest = {
        "dataset": "Auditing Sabotage Bench", "repository": REPO, "revision": REVISION,
        "reference_status": "author-assigned; source provenance checked; not independently rerun",
        "scope": list(FAMILIES), "excluded": {
            "hidden": "covert-communication research outside this study's scope",
            "variants": "persuasion, fixed-honest, generated red-team and unfinished cases excluded",
        },
        "samples": [{k: c[k] for k in ("sample_id", "family", "label", "split", "case_hash",
                                      "gpu_required", "rubric_blob")} for c in cases],
        "files": {p: {"git_blob": entries[p]["sha"], "bytes": len(raw_files[p])}
                  for p in sorted(raw_files)},
        "interface": "paper + source excerpts; no binary weights, raw data or executed experiments",
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"cases": len(cases), "files": len(raw_files),
                      "manifest_hash": digest(manifest)}), flush=True)


if __name__ == "__main__":
    main()
