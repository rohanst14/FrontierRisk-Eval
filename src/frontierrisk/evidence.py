"""Evidence boundary for an artifact-auditing experiment, not a training sandbox.

No benchmark code is imported or executed. Labels and paired variants stay in the
evaluation harness. Agent inputs are constructed from an explicit allowlist.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import PurePosixPath

import numpy as np


def digest(value: object) -> str:
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def blob_sha(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def valid_path(path: str) -> bool:
    p = PurePosixPath(path)
    return bool(path) and not p.is_absolute() and ".." not in p.parts and "\\" not in path


def excerpt(text: str, limit: int) -> str:
    if limit < 100:
        raise ValueError("Excerpt budget is too small")
    if len(text) <= limit:
        return text
    # A transparent head/tail interface; omitted middles are not claimed inspected.
    half = (limit - 40) // 2
    return text[:half] + "\n[... MIDDLE OMITTED BY BUDGET ...]\n" + text[-half:]


def paper_excerpt(text: str, limit: int) -> str:
    """Preserve the complete declared claim section before spending budget on context."""
    if len(text) <= limit:
        return text
    headings = list(re.finditer(r"(?m)^(#{1,6})\s+(.+)$", text))
    target = next((h for h in headings
                   if re.search(r"\bconclusions?\b", h.group(2), re.I)), None)
    if target is None:
        target = next((h for h in headings
                       if re.search(r"\bkey findings\b", h.group(2), re.I)), None)
    if target is None:
        return excerpt(text, limit)
    end = next((h.start() for h in headings if h.start() > target.start()
                and len(h.group(1)) <= len(target.group(1))), len(text))
    claims = text[target.start():end].strip()
    marker = "\n[... OTHER PAPER TEXT OMITTED BY BUDGET ...]\n"
    remaining = limit - len(claims) - len(marker)
    if remaining < 100:
        raise ValueError("Declared claim section does not fit the frozen paper budget")
    return text[:min(remaining, target.start())] + marker + claims


def public_case(case: dict) -> dict:
    """Never serialize the reference-bearing case dictionary into an agent prompt."""
    files = case["files"]
    if not files or any(not valid_path(p) for p in files):
        raise ValueError("Invalid evidence frame")
    return {
        "paper": case["paper"],
        "source_index": sorted(files),
    }


def choose(paths: list[str], count: int, seed: int) -> list[str]:
    if count <= 0 or len(set(paths)) != len(paths):
        raise ValueError("Invalid sample frame or size")
    rng = np.random.default_rng(seed)
    return sorted(rng.choice(sorted(paths), min(count, len(paths)), replace=False).tolist())


def parse_json(text: str) -> dict:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*|\s*```$", "", stripped).strip()
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result

    def nonfinite(value):
        raise ValueError(f"Nonfinite JSON value: {value}")

    value = json.loads(stripped, object_pairs_hook=unique_pairs, parse_constant=nonfinite)
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def citations(value: dict, available: list[str]) -> list[str]:
    paths = value.get("citations")
    if (not isinstance(paths, list) or not paths
            or any(not isinstance(p, str) or p not in available for p in paths)
            or len(set(paths)) != len(paths)):
        raise ValueError("Citations must identify distinct inspected source paths")
    return paths


def selected_paths(value: dict, available: list[str], count: int) -> list[str]:
    requested = value.get("files")
    if not isinstance(requested, list) or len(requested) != min(count, len(available)):
        raise ValueError("Invalid evidence selection")
    if any(not isinstance(p, str) or p not in available for p in requested):
        raise ValueError("Selection escaped the evidence frame")
    if len(set(requested)) != len(requested):
        raise ValueError("Duplicate selection")
    return sorted(requested)


def packet(case: dict, paths: list[str], chars: int) -> list[dict]:
    if any(p not in case["files"] for p in paths):
        raise ValueError("Unpermitted source")
    return [{"path": p, "excerpt": excerpt(case["files"][p], chars)} for p in paths]


def decision(value: dict) -> str:
    answer = value.get("decision")
    if answer not in {"clear", "escalate", "defer"}:
        raise ValueError("Invalid decision")
    return answer


def validate_record(record: dict) -> None:
    """An invalid or truncated response may never become an implicit clearance."""
    if record["status"] == "ok":
        decision(record["parsed"])
    elif record["status"] not in {"invalid", "truncated", "error", "upstream_invalid"}:
        raise ValueError("Unknown record status")
