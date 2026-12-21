"""Canonical serialization and provenance; no credentials are recorded."""

import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def read_jsonl(path):
    with Path(path).open() as handle:
        return [json.loads(line) for line in handle if line.strip()]


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")


def environment():
    packages = {}
    for name in [
        "numpy",
        "scipy",
        "matplotlib",
        "torch",
        "transformers",
        "huggingface-hub",
        "pyarrow",
    ]:
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            pass
    source = {p.name: file_digest(p) for p in sorted(Path(__file__).parent.glob("*.py"))}
    return {"python": platform.python_version(), "packages": packages, "source_sha256": source}
